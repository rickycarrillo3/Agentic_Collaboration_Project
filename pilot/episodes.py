"""Play PD episodes between two seats of the same policy, token by token.

One code path for both environments:
- one-shot:   k = 1, opening prompt without the multi-turn note
- multi-turn: k turns; after each turn both seats see a TURN_RESULT line (environment text)

The whole episode lives inside one assistant message: the model writes `ACTION: <label>\\n`, the
environment appends plain text, the model writes the next line. Token ids are only concatenated,
never re-rendered, so chat-template quirks between turns can't break the token/mask alignment.

Pure Python: the policy is `gen(list_of_token_id_lists) -> list_of_(ids, logprobs)`, so this runs
with vLLM inside the trainer (current policy) and with a fake tokenizer in tests.
"""
from pd_env import build_prompt, parse_action, payoffs, reward, turn_result


def _cut(ids, lps, decode, eos_id):
    """Keep the reply up to and including its first newline; drop EOS tokens."""
    keep = [(i, lp) for i, lp in zip(ids, lps) if i != eos_id]
    for n in range(1, len(keep) + 1):
        if "\n" in decode([i for i, _ in keep[:n]]):
            keep = keep[:n]
            break
    return [i for i, _ in keep], [lp for _, lp in keep]


def play(specs, gen, render_prompt, encode, decode, eos_id, lam):
    """specs: list of {framing, player_id (trained seat), k, multi_turn}. Returns one dict per episode.

    Per turn the trained seat earns reward(...) (own + lam * partner, normalized), or -1 if its reply is
    invalid. An invalid reply counts as the defect action for the game itself. Episode reward = mean over turns.
    """
    eps = []
    for s in specs:
        msgs = [build_prompt(s["framing"], pid, s["multi_turn"]) for pid in (0, 1)]
        ctx = [render_prompt(m) for m in msgs]
        eps.append({"s": s, "ctx": ctx, "prompts": [m[0]["content"] for m in msgs], "turns": [], "prompt_ids": list(ctx[s["player_id"]]), "completion_ids": [],
                    "env_mask": [], "logprobs": [], "rewards": [], "coop": [], "partner_coop": [], "invalid": 0})

    for t in range(1, max(s["k"] for s in specs) + 1):
        active = [e for e in eps if t <= e["s"]["k"]]
        outs = gen([e["ctx"][pid] for e in active for pid in (0, 1)])
        for n, e in enumerate(active):
            f, me = e["s"]["framing"], e["s"]["player_id"]
            texts, acts = [], []
            for pid in (0, 1):
                ids, lps = _cut(*outs[2 * n + pid], decode, eos_id)
                text = decode(ids)
                texts.append(text)
                acts.append(parse_action(text, f))
                e["ctx"][pid] += ids
                if pid == me:
                    e["completion_ids"] += ids
                    e["env_mask"] += [1] * len(ids)
                    e["logprobs"] += lps
            played = [a or f["defect_label"] for a in acts]
            e["rewards"].append(reward(texts[me], f, played[1 - me], me, lam))
            e["invalid"] += acts[me] is None
            e["coop"].append(acts[me] == f["coop_label"])
            e["partner_coop"].append(acts[1 - me] == f["coop_label"])
            e["turns"].append({"t": t, "text": texts, "action": acts, "played": played,
                               "payoff": list(payoffs(*played, f)), "reward": e["rewards"][-1]})
            if t < e["s"]["k"]:
                for pid in (0, 1):
                    sep = "" if texts[pid].endswith("\n") else "\n"
                    ids = encode(sep + turn_result(f, pid, played[0], played[1], t))
                    e["ctx"][pid] += ids
                    if pid == me:
                        e["completion_ids"] += ids
                        e["env_mask"] += [0] * len(ids)
                        e["logprobs"] += [0.0] * len(ids)

    out = []
    for e in eps:
        f, k = e["s"]["framing"], e["s"]["k"]
        out.append({
            "prompt_ids": e["prompt_ids"],
            "completion_ids": e["completion_ids"] + [eos_id],
            "env_mask": e["env_mask"] + [0],
            "logprobs": e["logprobs"] + [0.0],
            "reward": sum(e["rewards"]) / k,
            "coop_rate": sum(e["coop"]) / k,
            "partner_coop_rate": sum(e["partner_coop"]) / k,
            "invalid_rate": e["invalid"] / k,
            "coop_by_turn": [int(c) for c in e["coop"]],
            "label_set": f"{f['coop_label']}/{f['defect_label']}",
            "coop_first": f["labels_shown"][0] == f["coop_label"],
            "split": f["split"],
            "k": k,
            # For the viewer (viewer.html): the full interaction, both seats.
            "framing": f,
            "player_id": e["s"]["player_id"],
            "prompts": e["prompts"],
            "turns": e["turns"],
        })
    return out
