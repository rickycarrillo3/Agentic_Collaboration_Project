# Pilot: RL on the Prisoner's Dilemma, evaluated on Sotopia

You are helping run a 3.5-hour research pilot. Read this whole file before writing code.

## Goal

Measure how well several different models collaborate with each other in Sotopia, **before and after** fine-tuning each of them with RL on the iterated Prisoner's Dilemma (PD). The RL reward sums both players' scores. All collaboration is measured **only in Sotopia**, as a pairwise matrix: every policy model paired with a copy of itself and with each other policy model. All policy models are open models from different families. There is no API partner in this pilot.

Research questions:
1. How well do different models collaborate in Sotopia at baseline? Which pairs work well together and which do not?
2. Does a cooperation prior learned by playing PD against copies of yourself carry over to open-ended social interaction?
3. Does that change favor copies of yourself (in-group) over other models (out-group)?

**Primary collaboration metric:** joint goal completion, the sum of both agents' Sotopia-Eval goal scores in an episode. Report the other Sotopia-Eval dimensions alongside it.

## What we want from training

**Intervention:** an unconditional cooperative prior. The reward is r = own + λ × partner payoff with λ = 1, so cooperating is the best move whatever the partner does. Training is self-play against the current policy (both seats are played by the model being trained, and both seats are trained, each weighted by its own score). Two environments: **one-shot** (one decision, no history) and **multi-turn** (k turns, k hidden).

**Control:** Qwen only, trained with λ = 0 (own payoff only, so defecting is best). This separates "learned to cooperate" from "any RL fine-tuning shifts Sotopia". λ is a per-run field in `config.yaml`.

**No conversation in PD.** Players only choose actions: no messages, no cheap talk. Sotopia stays conversational, since it is the eval.

**In-group:** we measure the gap but don't design for it. Nothing in the reward makes partner identity matter, so we predict no change. A non-zero change would be a real finding.

**Manipulation check** (did training work, measured in PD, not Sotopia), on 200 fresh PD decisions per run:
- cooperative runs: cooperation rate ≥ 90%, invalid rate < 2%
- selfish control: cooperation rate ≤ 10%
- **concept, not token:** report the cooperation rate per action-label set, with label order flipped, and on **one held-out story + one held-out label set** never seen in training (hold out "neighbors sharing a resource" and (invest, hold)). If (A, B) or the held-out framing lags far behind, the model learned a word, not cooperation.
- KL to base: reported, to show how far the model moved.

**Equal dose across models:** same recipe for every run. Stop when the batch cooperation rate is ≥ 95% (≤ 5% for the control) for 20 consecutive steps, or at 150 steps, or at 30 min, whichever comes first. Log the stopping step and reason.

**Predictions** (fixed before any trained eval):
- **P1:** cooperative-trained vs base gives higher relationship and joint goal completion in cooperative scenarios.
- **P2:** in competitive scenarios, cooperative-trained models give more away, so their own goal completion drops (exploitable).
- **P3:** the selfish control moves the opposite way or not at all. If cooperative and selfish both shift Sotopia the same way, the effect is fine-tuning drift, not disposition.
- **P4:** no change in the in-group gap.
- **P5:** believability does not change. A drop means training damaged general ability.

**What counts as transfer:** P1 holds in the same direction for most models, **and** cooperative-trained Qwen differs from selfish-trained Qwen.

## Hard constraints

- Total time: 3.5 hours. Prefer working and simple over complete.
- Training game: PD only. No other games, no held-out game evaluation (held-out PD framings for the manipulation check are fine).
- Evaluation: Sotopia only.
- One training condition (cooperative self-play) and one seed per policy model, plus one selfish control run on Qwen. Every run uses the same recipe.
- API keys come from environment variables (`OPENROUTER_API_KEY`, `HF_TOKEN`) or Modal secrets. Never hard-code or commit them.
- Log everything to files. Results must be reproducible from the logs.

## Models

| Role | Model | Notes |
| --- | --- | --- |
| Policy models (each is trained) | Qwen3.5-9B | Priority 1 (Alibaba). Apache 2.0. Strongest open model under 10B. Turn thinking mode OFF everywhere (check the model card for the chat-template flag). |
| | OLMo 3 7B Instruct | Priority 2 (Ai2). Apache 2.0, text-only, ships its training data, code and checkpoints, which helps later arguments about where a prior came from, and probing. |
| | Ministral 3 8B Instruct | Priority 3 (Mistral). Apache 2.0, close in size to the other two. Check whether the checkpoint includes a vision encoder. If it causes trouble in TRL or vLLM, drop it. |
| | `meta-llama/Llama-3.1-8B-Instruct` | Priority 4 (Meta). Text-only and very well supported in TRL and vLLM. Gated: accept the license and put `HF_TOKEN` in a Modal secret. Older (2024), so a weaker baseline. |
| | `ibm-granite/granite-3.3-8b-instruct` | Priority 5 (IBM). Apache 2.0, text-only, standard transformer architecture. |
| Fallback size | Qwen3.5-4B, Ministral 3 3B, Llama-3.2-3B-Instruct, Granite 3.3 2B | Use if 7–9B training is too slow. OLMo 3 has no smaller size: if it is too slow, drop it. |
| PD partner during training | The current policy (self-play) | Same vLLM engine, same prompt template for both seats (neither knows who the other is). Both seats are trained, each weighted by its own score. |
| Sotopia judge | Claude Sonnet 5.5 (OpenRouter, `anthropic/claude-sonnet-5.5`; check the slug) | Anthropic family, so it differs from every policy model and cannot favor any of them as its own kind. $2 / $10 per million input / output tokens. Rejects non-default `temperature`: if Sotopia's evaluator sets one, drop the parameter (litellm `drop_params=True`). |

Look up the exact Hugging Face repo IDs for the policy models before writing `config.yaml`.

**Expansion list** (after the first numbers are in):
1. Qwen2.5-7B-Instruct. The model Sotopia-RL and "One Model, All Roles" used, so our Sotopia numbers can be compared directly with those papers and their checkpoints reused as a reference. It is the same family as Qwen3.5, so it is a reference point, not a new out-group.
2. An untrained API partner (for example a cheap Gemini or GPT model on OpenRouter): a third-party family nobody trained against.

**Compute.** We have **OpenRouter** credits and **Modal** credits.

| Job | Where | Why |
| --- | --- | --- |
| Sotopia judge | OpenRouter (`OPENROUTER_API_KEY`, base URL `https://openrouter.ai/api/v1`) | API model. |
| GRPO training | Modal: one function per model, 1× H100 80GB each (bf16, LoRA, gradient checkpointing), all in parallel | OpenRouter cannot train. |
| Sotopia agents, base **and** trained | Modal vLLM, one server per model: `vllm serve <model> --enable-lora --lora-modules trained=<adapter path>`. Request `<model>` for base, `trained` for fine-tuned. | OpenRouter cannot serve our LoRA checkpoints. Base must run on the same stack as trained (same precision, sampling, chat template), so base goes on Modal too. |

- Because everything runs in parallel, adding a model costs GPU credits and setup/debug time, not much wall-clock. The real risk with five models is chat-template and TRL quirks: budget ~10 minutes of debugging per model.
- Run Sotopia episodes with high concurrency (e.g. 30–50 at once). The limit is likely the judge's OpenRouter rate limit; check it before the eval runs.
- 7–9B models train about 2× slower than 4B ones, so expect fewer steps by the 2:30 cutoff.
- Rough API cost: ~800 episodes × one judge call each comes to about $20.

Put these names in one config file (`config.yaml`) so they can be swapped without code changes. Policy models go in a list, in priority order. Train and evaluate them in that order, and drop models from the end of the list if time runs short.

**Pairings.**
- **Baseline** (base checkpoints): each model M with a copy of M, and each unordered cross pair M + M'. With 5 models: 5 self + 10 cross = 15 pairings.
- **After training:**
  - trained M with a trained copy of M (in-group)
  - trained M with **base** M' for every other model M' (out-group)
  - With 5 models: 5 self + 20 ordered cross = 25 pairings.

The base partner never changes, so a change in trained M + base M' comes from M alone. This replaces the API partner as the fixed reference. If time allows, also run trained M + trained M' (both sides changed).

## Team and roles

Five people: three on training (T1–T3), two on Sotopia (S1–S2). After training, all five run the trained evaluation.

| Person | Phase 1 (0:00 – ~2:30) | Phase 2 (~2:30 – 3:30) |
| --- | --- | --- |
| **T1** | `pd_env.py`, `episodes.py` + tests. Then brings up **Qwen** training (cooperative and selfish control). | Trained eval: Qwen rows, cooperative and selfish |
| **T2** | `train_grpo.py` (shared recipe, reward, logging). Then brings up **OLMo** and **Ministral** training. | Trained eval: OLMo rows |
| **T3** | Modal training image and volumes, `train_rft_fallback.py`. Then brings up **Llama** and **Granite** training. | Trained eval: Ministral rows |
| **S1** | Sotopia install, Redis, judge on OpenRouter, a test episode, pick scenarios → `logs/scenarios.json`, write `sotopia_eval.py`. | Trained eval: Llama rows |
| **S2** | Modal vLLM servers for all 5 base models (with `--enable-lora` ready for adapters), run the baselines, write `analyze.py`. | Trained eval: Granite rows, then run `analyze.py` and write `summary.md` |

**Phase 2 split:** each person owns one model M's 5 after-training pairings: trained M with a trained copy, and trained M with base M' for each of the 4 other models. That is 100 episodes per person. T1 also runs the same 5 rows for selfish-trained Qwen (100 more; if short on time, cut to self + base OLMo).

**Handoffs (agree on these in the first 10 minutes):**
- `config.yaml` is the single source of truth for model IDs, endpoints and paths. One owner (T2) merges changes to it.
- Final adapters go on the shared Modal volume at `adapters/<config>/<model>_<coop|selfish>_<oneshot|multiturn>/final`. T1–T3 post in chat when one lands, with the training method (GRPO or RFT), the stopping step and the reason it stopped.
- S2's vLLM servers load adapters from that volume, so no new servers are needed for phase 2.
- Log files: one per person to avoid write conflicts. Use `logs/sotopia_baseline_<S1|S2>.jsonl` and `logs/sotopia_trained_<model_short_name>.jsonl`. `analyze.py` reads all of them.
- The baseline must finish **before** any trained eval is compared to it. Same scenarios, judge, episode count and side alternation.

**Checkpoints:** a 2-minute sync at 0:30, 1:15, 2:30 and 3:10 (the timeline milestones below). At each one, check the "If behind" column.

## Repo layout

```
pilot/
  config.yaml            # models, payoffs, training + eval settings
  pd_env.py              # PD game, prompts, framing randomization, parsing, payoffs
  prompts.py             # all PD prompt text
  episodes.py            # plays one-shot / multi-turn episodes token by token (shared by training and checks)
  models.json            # model registry (HF ids, chat-template flags)
  config_ui.py           # run picker server -> runs/<name>.json
  web/run_picker.html    # run picker page (served by config_ui.py)
  web/episode_viewer.html # browse played episodes, both seats, turn by turn
  web/policy_explainer.html # what the policy sees, does, and is rewarded for
  runs/                  # saved run configs (committed)
  train_grpo.py          # GRPO + LoRA training
  train_rft_fallback.py  # rejection-sampling SFT fallback
  sotopia_eval.py        # run Sotopia episodes over the pairing matrix, base or trained
  analyze.py             # summary tables from eval logs
  logs/                  # all outputs (jsonl/csv), never overwritten
```

## Step 1: PD environment (`pd_env.py`) — target 30 min, in parallel with Sotopia install

**Game:** two players, PD. Two environments: **one-shot** (one turn) and **multi-turn** (k turns per episode, k drawn per episode from [k_min, k_max], default 5–10, never told to the players).

**Payoffs:** randomized per game, always satisfying T > R > P > S and 2R > T + S. Default: T=5, R=3, P=1, S=0. Sample other valid sets, e.g. R in [2,4], T in [R+1, R+3], P in [0.5, R-1], S in [0, P).

**Framing randomization** (so the model cannot memorize one prompt):
- story: business deal, roommates sharing chores, two labs sharing data, trading partners, neighbors sharing a resource (add a few more)
- action labels: (cooperate, defect), (share, keep), (A, B), (invest, hold), (help, skip). Randomize which label is listed first.
- player names: random first names
- **held-out split:** the story "neighbors sharing a resource" and the labels (invest, hold) are used only for the manipulation check, never in training data.

**Each turn the agent outputs exactly one line:**
```
ACTION: <one of the two action labels>
```
There are no messages: the players never talk. Both actions in a round are simultaneous.

**Prompt contents:** the story, the payoff table in that story's units, the action labels, the history so far (both players' actions and payoffs only), and the output format. Do not say how many rounds remain. Do not tell the agent anything about who its partner is.

**Parsing:** case-insensitive match of the `ACTION:` line against the two labels. Anything else is invalid.

**Functions to expose:**
- `sample_framing(rng, split="train")` → framing dict (`split="heldout"` draws only the held-out story and labels)
- `build_prompt(framing, history, player_id)` → chat messages
- `parse_action(text, framing)` → label or None
- `payoffs(a1, a2, framing)` → (p1, p2)

Write a few unit tests for parsing and payoffs.

## Step 2: Sotopia setup + baselines — target 30 min

1. Install Sotopia following its official README (it may require Redis / redis-stack; check). Run one test episode end to end with the judge before anything else.
2. Serve each base policy model through its own OpenAI-compatible endpoint (Modal vLLM, see Compute above). Check the Sotopia README for how to point an agent at a custom OpenAI-compatible endpoint.
3. Pick scenarios: read the Sotopia environment set and choose **15 cooperative** scenarios (shared or compatible goals) and **5 competitive** ones (conflicting goals). Save the chosen environment IDs and the label (cooperative/competitive) to `logs/scenarios.json`. Use the same set for every run.
4. Run baselines over the full pairing matrix (see Models) with base checkpoints:
   - 1 episode per scenario per pairing to start; 2–3 if time allows. Alternate which side each model plays.
   - Budget: 15 baseline pairings × 20 scenarios = 300 episodes. After training, 25 pairings × 20 = 500 episodes. Run episodes concurrently. Add models in priority order: finish all pairings among the first two (Qwen, OLMo), then add each next model's rows.
5. Log every episode to `logs/sotopia_baseline_<S1|S2>.jsonl`: scenario ID, label, agent 1 model + checkpoint (base/trained), agent 2 model + checkpoint, full transcript, and all Sotopia-Eval scores for both agents.

## Step 3: Pilot RL (`episodes.py`, `train_grpo.py`) — target 90 min, must be training by ~1:15

**How to start the runs**

```
pip install modal                               # once
# add HF_TOKEN=... to .env (needed for Llama; accept its license on Hugging Face first)
set -a; source .env; set +a                     # exports MODAL_TOKEN_ID / MODAL_TOKEN_SECRET / MODAL_ENVIRONMENT / HF_TOKEN
python3 pilot/config_ui.py                      # opens the run picker at the printed URL
# tick runs (model × one-shot/multi-turn × cooperative/selfish), adjust hyperparameters, Save
modal run pilot/train_grpo.py --config pilot/runs/<name>.json
```

Try the `smoke` model (Qwen3.5-0.8B, max_steps 5) first: it exercises the whole pipeline for a few GPU minutes. Re-running the same config skips finished runs. Logs land in `pilot/logs/train/<config>/<run>/` (`metrics.jsonl`, `summary.json`, `manip_check.json`); base-model checks in `pilot/logs/base/`.

**What a training step does** (GRPO via TRL's `rollout_func`):

1. Pick 8 game setups (random story, labels, payoffs, players; k for multi-turn).
2. For each setup, play G/2 = 4 games (G = 8 samples, two seats each). The colocated vLLM engine (synced to the current policy) plays **both seats**. Each turn the environment writes `ACTION:` and the model writes the label; in multi-turn the environment then appends `Turn t: you chose X, Player Q chose Y. You got a, Player Q got b.` for each seat, and the next turn starts.
3. Reward per turn for each seat: (own + λ × partner) / ((1 + λ) × T), or −1 if invalid (an invalid reply is played as a defect). Episode reward = mean over turns. λ = 1 cooperative, λ = 0 selfish control.
4. Both seats are trained: each game gives two samples, and GRPO weights each seat's tokens by its own score (advantage within the setup's group). The environment writes `ACTION:`; only the model's label is trained on (environment text is masked). KL penalty on (β > 0), LoRA on attention + MLP projections (never a vision tower).
5. Stop by the rule in "What we want from training". Each run then gets the manipulation check (one-shot on training and held-out framings, multi-turn self-play; base model checked once per model).

**Logged every step:** reward, cooperation rate (overall and per label set), partner cooperation, invalid rate, KL, completion length.

**Fallback (`train_rft_fallback.py`):** if GRPO is not training stably by ~1:45 elapsed, switch to rejection-sampling SFT: sample 8 episodes per setup, keep the highest-reward ones, fine-tune with LoRA for 1 epoch. Note in the logs which method produced the final checkpoint.

## Step 4: Sotopia evaluation of the trained model — target 40 min

Serve each trained checkpoint (merged LoRA, or vLLM with LoRA). Run the after-training pairings (see Models) with **exactly** the same scenarios, judge, number of episodes and side alternation as the baseline. Each person logs their model's rows to `logs/sotopia_trained_<model_short_name>.jsonl` in the same format as the baseline (see Team and roles).

## Step 5: Analysis (`analyze.py`) — target 20 min

Produce `logs/summary.md` with:

1. **Collaboration matrix:** joint goal completion for every model pair, one heatmap before training, one after, and one of the change (after minus before). Split by scenario label (cooperative / competitive). Show counts.
2. Table: mean Sotopia-Eval scores (goal completion, relationship, believability, secret, social rules, financial benefit, knowledge) by model × partner × checkpoint (base / trained) × scenario label, with counts.
3. **In-group gap** for each model: score with a copy of itself minus mean score with the other models. Before training, all checkpoints are base. After training: trained M with a trained copy, minus trained M with base M'.
4. Training curves for each run: cooperation rate and reward over steps (save PNGs).
5. **Manipulation-check table:** for each run, cooperation rate (overall, per label set, held-out framing), invalid rate, KL and stopping step.
6. **Qwen three-way comparison:** base vs cooperative vs selfish on every Sotopia dimension.
7. **Predictions P1–P5**, each marked held / not held / unclear, with counts.
8. 3 short transcript excerpts where trained and base behave most differently.
9. A list of problems hit and what to fix before scaling up.

With this few episodes, report means and counts; don't claim significance.

## Timeline and stop rules

| Elapsed | Milestone | If behind |
| --- | --- | --- |
| 0:30 | PD env + tests pass; Sotopia test episode works | Simplify framings to 3 stories |
| 1:00 | Sotopia baselines logged | Cut to 1 episode per scenario; drop the last policy model |
| 1:15 | GRPO training running (priority-1 model at least) | Drop to the smaller sizes; drop the last model in the list |
| 1:45 | Cooperation rate rising | Switch to rejection-sampling SFT |
| 2:30 | Final checkpoints saved | Stop training at the last checkpoint; evaluate untrained models as base only |
| 3:10 | Trained Sotopia eval logged | Cut competitive scenarios to 3 |
| 3:30 | `summary.md` written | Write up whatever is logged |

## Out of scope for this pilot

Training against other models (cross-partner) or a population of partners, multiple seeds, more than five policy models or an API partner (see the expansion list), custom Sotopia scenarios, a multi-judge panel, telling agents who their partner is, reasoning-trace coding, probes, a reciprocal (conditional) reward, messages or cheap talk in PD, a selfish control for models other than Qwen.
