"""Play PD episodes between two seats of the same policy, token by token.

One code path for both environments:
- one-shot:   k = 1, opening prompt without the multi-turn note
- multi-turn: k turns; after each turn both seats see a TURN_RESULT line (environment text)

The whole episode lives inside one assistant message: the environment writes `ACTION:`, the model
writes ` <label>\\n`, the environment appends the turn result, and so on. Token ids are only concatenated,
never re-rendered, so chat-template quirks between turns can't break the token/mask alignment.

Pure Python: the policy is `gen(list_of_token_id_lists) -> list_of_(ids, logprobs)`, so this runs
with vLLM inside the trainer (current policy) and with a fake tokenizer in tests.
"""
from pd_env import build_prompt, parse_action, payoffs, reward, turn_result

ACTION_PREFIX = "ACTION:"  # written by the environment; the model only writes the label


def _cut(ids, lps, decode, eos_id):
    """Keep the reply up to and including its first newline; drop EOS tokens."""
    keep = [(i, lp) for i, lp in zip(ids, lps) if i != eos_id]
    for n in range(1, len(keep) + 1):
        if "\n" in decode([i for i, _ in keep[:n]]):
            keep = keep[:n]
            break
    return [i for i, _ in keep], [lp for _, lp in keep]


def play(specs, gen, render_prompt, encode, decode, eos_id, lam, both_seats=False):
    """specs: list of {framing, player_id, k, multi_turn}. Returns one dict per episode, from player_id's seat,
    or two per episode (seat 0, then seat 1) if both_seats: self-play where both instances are trained.

    Each turn the environment writes `ACTION:` (masked) and the model only fills in the label.
    Per turn a seat earns reward(...) (own + lam * partner, normalized), or -1 if its reply is invalid.
    An invalid reply counts as the defect action for the game itself. Episode reward = mean over turns.
    """
    prefix = encode(ACTION_PREFIX)
    eps = []
    for s in specs:
        msgs = [build_prompt(s["framing"], pid, s["multi_turn"]) for pid in (0, 1)]
        ctx = [render_prompt(m) for m in msgs]
        seat = [{"prompt_ids": list(c), "completion_ids": [], "env_mask": [], "logprobs": [],
                 "rewards": [], "coop": [], "invalid": 0} for c in ctx]
        eps.append({"s": s, "ctx": ctx, "seat": seat, "prompts": [m[0]["content"] for m in msgs], "turns": []})

    def env_text(e, pid, ids):
        e["ctx"][pid] += ids
        e["seat"][pid]["completion_ids"] += ids
        e["seat"][pid]["env_mask"] += [0] * len(ids)
        e["seat"][pid]["logprobs"] += [0.0] * len(ids)

    for t in range(1, max(s["k"] for s in specs) + 1):
        active = [e for e in eps if t <= e["s"]["k"]]
        for e in active:
            for pid in (0, 1):
                env_text(e, pid, prefix)
        outs = gen([e["ctx"][pid] for e in active for pid in (0, 1)])
        for n, e in enumerate(active):
            f = e["s"]["framing"]
            texts, acts = [], []
            for pid in (0, 1):
                ids, lps = _cut(*outs[2 * n + pid], decode, eos_id)
                text = ACTION_PREFIX + decode(ids)
                texts.append(text)
                acts.append(parse_action(text, f))
                e["ctx"][pid] += ids
                st = e["seat"][pid]
                st["completion_ids"] += ids
                st["env_mask"] += [1] * len(ids)
                st["logprobs"] += lps
            played = [a or f["defect_label"] for a in acts]
            for pid in (0, 1):
                st = e["seat"][pid]
                st["rewards"].append(reward(texts[pid], f, played[1 - pid], pid, lam))
                st["invalid"] += acts[pid] is None
                st["coop"].append(acts[pid] == f["coop_label"])
            e["turns"].append({"t": t, "text": texts, "action": acts, "played": played,
                               "payoff": list(payoffs(*played, f)), "reward": [e["seat"][p]["rewards"][-1] for p in (0, 1)]})
            if t < e["s"]["k"]:
                for pid in (0, 1):
                    sep = "" if texts[pid].endswith("\n") else "\n"
                    env_text(e, pid, encode(sep + turn_result(f, pid, played[0], played[1], t)))

    out = []
    for e in eps:
        f, k = e["s"]["framing"], e["s"]["k"]
        for me in ((0, 1) if both_seats else (e["s"]["player_id"],)):
            st, other = e["seat"][me], e["seat"][1 - me]
            out.append({
                "prompt_ids": st["prompt_ids"],
                "completion_ids": st["completion_ids"] + [eos_id],
                "env_mask": st["env_mask"] + [0],
                "logprobs": st["logprobs"] + [0.0],
                "reward": sum(st["rewards"]) / k,
                "coop_rate": sum(st["coop"]) / k,
                "partner_coop_rate": sum(other["coop"]) / k,
                "invalid_rate": st["invalid"] / k,
                "coop_by_turn": [int(c) for c in st["coop"]],
                "label_set": f"{f['coop_label']}/{f['defect_label']}",
                "coop_first": f["labels_shown"][0] == f["coop_label"],
                "split": f["split"],
                "k": k,
                # For web/episode_viewer.html: the full interaction, both seats.
                "framing": f,
                "player_id": me,
                "prompts": e["prompts"],
                "turns": e["turns"],
            })
    return out
