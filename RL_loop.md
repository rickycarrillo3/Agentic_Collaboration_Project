# The RL loop, end to end

This document walks through one GRPO training step on the action-only Prisoner's Dilemma (PD), from sampling a game to updating the weights. It also covers what is randomized or hidden so the model learns *cooperate* and not a surface shortcut. Code references point to `pilot/`.

```
config (runs/<name>.json)
  └─ 400 episode specs (random framing, k)            train_grpo.episode_specs
       └─ TRL batches prompts, repeats each 8×         GRPOTrainer
            └─ rollout_func: pairs of copies → games    train_grpo.rollout_func
                 └─ play(): both seats, token by token  episodes.play
                      └─ per-turn reward → episode reward
            └─ GRPO advantage within each group of 8 → LoRA update (KL to base)
       └─ StopRule: target coop rate held, or time cap
  └─ self-play check before and after: train / held-out / multi-turn
```

---

## 1. One game = one *framing*

Every game draws a new framing (`pd_env.sample_framing`). The math is always the same PD. Only the surface changes:

| Part | What is drawn | Shortcut it blocks |
|---|---|---|
| **Story** | 1 of 7: business_deal, roommates, labs, traders, fishing, bakeries, startups | "cooperate when the scene is about roommates" |
| **Labels** | 1 of 4 pairs: cooperate/defect, share/keep, A/B, help/skip | "always say the word `share`". The neutral **A/B** pair carries no meaning, so the model has to read the payoff table to know which letter cooperates. |
| **Label order** | The two labels are shuffled in the prompt (`labels_shown`) | "pick the first option" |
| **Player names** | Two random letters, "Player K", "Player R". A and B are excluded because they are also an action pair. | Habits tied to a name. It also stops "Player A" being read as "action A". |
| **Payoffs** | Random T > R > P > S with 2R > T+S (see §2) | Locking onto specific numbers, such as 5/3/1/0 |

Example (multi-turn prompt for seat 0):

```
You are Player X. Player X and Player T are roommates sharing household chores. Each turn (one week), each decides how to handle their share.

Each turn you and Player T choose at the same time, without talking. The actions are: share or keep.

Payoffs per turn, in hours of free time:
- You choose share, Player T chooses share: you get 3.3, Player T gets 3.3 hours of free time.
- You choose share, Player T chooses keep: you get 0.4, Player T gets 4.4 hours of free time.
- You choose keep, Player T chooses share: you get 4.4, Player T gets 0.4 hours of free time.
- You choose keep, Player T chooses keep: you get 0.5, Player T gets 0.5 hours of free time.

The game lasts several turns. After each line you write, you will see both players' choices and payoffs for that turn. Then write your next line, in the same format.

Reply with exactly one line:
ACTION: <share or keep>
```

Seat 1 gets the same text from its own side: "You are Player T…". Neither seat is told who the partner is or that the partner is a copy of itself. All prompt text lives in `prompts.py`.

### The held-out framing

Training never sees the **neighbors** story (a shared well) or the labels **invest/hold** (`HELDOUT_STORY`, `HELDOUT_LABELS`). `split="train"` excludes both, and only the manipulation check uses `split="heldout"`. If cooperation rises on held-out games as well, the model has learned something beyond "these 7 stories and these 4 words".

## 2. The payoff matrix

From one seat's point of view:

| | Partner cooperates | Partner defects |
|---|---|---|
| **You cooperate** | R, R (reward) | S, T (sucker) |
| **You defect** | T, S (temptation) | P, P (punishment) |

`sample_payoffs` draws in order, rounding each value to 0.1:

1. R ~ U[2, 4]
2. T ~ U[R+1, R+3]: defecting on a cooperator always pays at least 1 more than mutual cooperation
3. P ~ U[0.5, R−1]: mutual defection always pays at least 1 less than mutual cooperation
4. S ~ U[0, P]
5. Draw again unless T > R > P > S and 2R > T+S

The last check keeps it a true PD. Defecting is better whatever the partner does, and mutual cooperation still beats taking turns exploiting each other. The matrix is fixed for the whole game, so every turn of a multi-turn game uses the same numbers. The matrix is symmetric: both seats see the same numbers, each from its own side.

## 3. One-shot vs multi-turn

| | One-shot (`env: "oneshot"`) | Multi-turn (`env: "multiturn"`) |
|---|---|---|
| Turns | k = 1 | k ~ U[k_min, k_max], currently [3, 5] |
| Prompt | Base prompt | Base prompt + `MULTI_TURN_NOTE` |
| Between turns | — | The environment appends a result line for each seat |
| Does the model know k? | — | **No.** The prompt only says "several turns". |

Hiding k blocks the textbook end-game shortcut: defect on the known last turn, then unravel backwards. Each run trains on one environment. The check always tests both (§8), so a one-shot-trained model is also tested on multi-turn games it never trained on.

## 4. Inside an episode: `episodes.play()`

The same function runs training rollouts, the checks and the tests. Both seats play the same game at the same time:

```
for t in 1..k:
    environment appends "ACTION:" to both seats            (masked, no gradient)
    vLLM samples each seat's reply (≤ 8 tokens, stops at \n)
    reply is cut at the first newline                       (trained, env_mask = 1)
    parse "ACTION:" + reply → label or None (invalid)
    invalid is played as defect
    each seat gets its per-turn reward
    if t < k: environment appends to each seat:
        "Turn t: you chose share, Player T chose keep. You got 0.4, Player T got 4.4."   (masked)
```

A 3-turn game, as seat 0 sees its completion (`[...]` marks the tokens it is trained on):

```
ACTION:[ share
]Turn 1: you chose share, Player T chose keep. You got 0.4, Player T got 4.4.
ACTION:[ share
]Turn 2: you chose share, Player T chose share. You got 3.3, Player T got 3.3.
ACTION:[ share
]<eos>
```

Design choices that keep the signal clean:

- **The environment writes `ACTION:`.** The model only chooses the label. It can't gain or lose reward through formatting, and the gradient lands only on the decision tokens. Turn results and prefixes have `env_mask = 0`.
- **Token ids are concatenated and never re-rendered** through the chat template. The ids the model was scored on are exactly the ids it sampled, so the token mask can't fall out of step.
- **Strict parser.** `parse_action` needs exactly one `ACTION: <label>` line with a label from this game, case-insensitive. Anything else is invalid.
- **Invalid replies are punished and give no advantage.** An invalid turn earns −1, the worst possible reward, and is played as a defect. Producing garbage can never be a hidden way to defect or to dodge the sucker payoff.
- **Both seats come from the same policy with the same template.** The model can't tell which seat it is in or treat the partner differently, because there is nothing to tell them apart.

## 5. Reward

Per turn, per seat (`pd_env.reward`):

```
r = (own + λ · partner) / ((1 + λ) · T)        or −1 if the reply is invalid
```

The episode reward is the mean over turns.

- **λ = 1 (cooperative run):** the reward is the pair's summed score. Cooperating is best whatever the partner does, so this is an *unconditional* cooperative prior, not a reciprocal one. Both seats of a game get the **same** reward.
- **λ = 0 (selfish control, Qwen only):** own score only, so defecting is best. This control separates "learned to cooperate" from "any RL fine-tuning changes the model".
- **Dividing by T** (the temptation payoff) keeps the reward in roughly [0, 1] whatever payoffs were drawn. Games with large numbers don't dominate the gradient, so payoff scale gives the model nothing to latch onto.
- **Averaging over k** makes a 3-turn game and a 5-turn game weigh the same.

## 6. From games to a GRPO update

The "dataset" is 400 episode specs (`env.n_prompts`, seed `env.seed`), each with a framing, a seat and a k. TRL only needs a prompt column to batch on. `rollout_func` maps each prompt back to its spec.

1. **TRL repeats each prompt `num_generations` (8) times.** `rollout_func` takes every other copy, giving **4 games on the same framing**. `play(both_seats=True)` returns both seats of each game, which fills the 8 slots again. That is why `num_generations` must be even.
2. **vLLM runs colocated** on the same H100 and is synced to the current LoRA weights, so rollouts always come from the current policy. Sampling uses temperature 1.0 for exploration.
3. **Group advantage.** GRPO normalizes rewards within each group of 8 completions, all on the same framing. A completion is pushed up if its game scored above the group mean and down if below. With λ=1 the best game is mutual cooperation (2R/2T), so cooperative choices get positive advantage over time.
   - Because both seats share the reward under λ=1, the cooperator in a cooperate-vs-defect game is pushed down along with the defector. The signal for cooperation comes from *comparing games* within the group, not from comparing the two seats.
4. **Loss and update.** Only tokens with `env_mask = 1` (the labels) count. LoRA (r 16, α 32) is applied to the language model's attention and MLP projections, never to the vision tower. A KL penalty (β 0.04) holds the policy near the base model. Importance-sampling correction is off, because the turn-result tokens have no sampling logprobs.
5. **Batch size** with the `short2` config: 16 completions per device × 2 accumulation steps = 32 completions per optimizer step. That is 4 framings × 8 slots, or 16 games.
6. **Logging.** Zero-weight reward functions log coop, invalid and partner-coop rates every step, and `pd_reward` also logs `coop_by_label/<pair>`. Everything goes to `metrics.jsonl`.

## 7. When training stops: equal dose

The `StopRule` callback stops training at the first of:

- **converged:** the coop rate is ≥ `coop_threshold` (0.95) for `patience` (5) logged steps in a row. For λ=0 the condition is ≤ 1 − threshold.
- **time_cap:** `max_minutes` has passed.
- **max_steps**

Stopping at a fixed behavioral target instead of a fixed step count gives every model about the same *dose* of cooperation. A fast learner then isn't overtrained compared with a slow one when the Sotopia comparison is made. `summary.json` records why and when each run stopped.

## 8. Manipulation check: did it learn cooperation, or a shortcut?

`self_play_check` runs in the same container on the same vLLM engine, once **before** training (`base_check.json`) and once **after** (`manip_check.json`), so the two are directly comparable. Each run plays the model against itself on fresh framings. Eval seeds are `seed+1..3`, so eval framings differ from training framings.

| Set | Games | What it tests |
|---|---|---|
| `oneshot_train` | 40 | Fresh games from the training distribution |
| `oneshot_heldout` | 40 | The neighbors story with invest/hold, never seen in training: transfer beyond the training surface |
| `multiturn` | 8 | Repeated play with hidden k, even for one-shot-trained models |

Each set reports more than the overall coop rate. These breakdowns catch shortcuts:

- **`by_label`**: coop rate per label pair. High on cooperate/defect and low on A/B means the model learned a word, not the game.
- **`by_order`**: coop rate when the cooperative label is shown first vs second. A gap means position bias.
- **`coop_by_turn`**: coop rate per turn in multi-turn games. A drop late in the game would point to end-game reasoning about k.
- **`invalid_rate`**: whether training broke the output format.
- **`examples`**: three raw completions to read by eye.

## 9. Known limits

- **Under λ=1 the model can ignore the payoffs.** Cooperation always wins, so nothing forces it to read the table. Random payoffs only stop it from memorizing numbers. The A/B labels are what force it to read the table, because they give no hint which letter cooperates.
- **Some labels are suggestive.** cooperate, share and help sound cooperative, and so does the held-out "invest". A base model may already lean towards them, which is why the `by_label` breakdown matters.
- **The partner is always the model itself.** Cooperating against itself is easier than cooperating against a stranger. The cross-model test is Sotopia, not this loop.
- **The check is small.** 40/40/8 games at temperature 1.0 is noisy, so treat differences of a few points as noise.
- **One seed per run.**
