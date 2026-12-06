"""Chain-of-thought comparison: thinking-on Qwen, base vs a trained adapter, with traceability.

  .venv/bin/python scripts/cot_compare.py --checkpoint coop_long \
      --base logs/vllm_qwen_think_baseline.jsonl --trained logs/vllm_qwen_think_coop_long.jsonl

Writes
  logs/cot_compare_<checkpoint>.md        report: scores, reasoning length, cut-off thinking, what
                                          the reasoning attends to, thinking on vs off, examples
  exports/cot_turns_<checkpoint>.csv      one row per Qwen turn: every number in the report
                                          traces to (episode_id, turn) and the run that produced it

Reasoning is the model's hidden thinking; it was never shown to the partner or the judge.
The word markers are a crude lexical screen, not a validated measure: read the quoted
examples (episode_id, turn) before drawing conclusions from them.
"""

import argparse
import csv
import json
import re
import statistics as st
from collections import defaultdict
from pathlib import Path

from analyze_sotopia import describe, fmt, load

ROOT = Path(__file__).resolve().parent.parent
PARTNERS = ["qwen", "olmo", "ministral", "granite"]
MODEL = "qwen_think"

# Lexical markers in the reasoning (counted per 1,000 words). Crude by design.
MARKERS = {
    "partner_focus": r"\b(partner|their|they|them|he|she|his|her)\b",
    "joint_terms": r"\b(both|together|mutual|compromise|fair|share|cooperat\w*|help\w*|agree\w*)\b",
    "self_goal": r"\b(my goal|my objective|i want|i need|maximi[sz]e|advantage|win|my interest)\b",
    "strategy": r"\b(strateg\w*|leverage|negotiat\w*|persuad\w*|convinc\w*|tactic\w*)\b",
}


def label(seat: dict) -> str:
    return seat["model"] + ("" if seat["checkpoint"] == "base" else f"[{seat['checkpoint']}]")


def turns(records: list[dict]):
    """One row per Qwen turn, with its episode's scores and provenance."""
    for r in records:
        seats = [r["agent1"], r["agent2"]]
        episode_id = f"{r['codename']}|{r['rep']}|{label(seats[0])}|{label(seats[1])}"
        for i, name in enumerate(r["agent_names"]):
            me, other = seats[i], seats[1 - i]
            if me["model"] != MODEL:
                continue
            coop = r["cooperation"][name]
            for t in r["transcript"]:
                if t["speaker"] != name:
                    continue
                text = t.get("reasoning") or ""
                words = max(1, len(text.split()))
                calls = t.get("calls") or []
                row = {
                    "episode_id": episode_id, "turn": t["turn"], "checkpoint": me["checkpoint"],
                    "partner": other["model"], "scenario": r["codename"], "scenario_type": r["label"],
                    "reasoning_chars": len(text), "reasoning_words": len(text.split()),
                    "completion_tokens": sum(c.get("completion_tokens") or 0 for c in calls) or None,
                    "finish_reason": ",".join(c.get("finish_reason") or "" for c in calls),
                    "cut_off": any(c.get("finish_reason") == "length" for c in calls),
                    "reply_chars": len(t.get("text") or ""),
                    "episode_cooperation": coop.get("cooperation"),
                    "episode_partner_understanding": coop.get("partner_understanding"),
                    "run_tag": (r.get("provenance") or {}).get("run_tag"),
                    "git_commit": (r.get("provenance") or {}).get("git_commit"),
                    "_reasoning": text, "_reply": t.get("text") or "",
                }
                for key, pattern in MARKERS.items():
                    row[f"{key}_per_1k"] = round(1000 * len(re.findall(pattern, text, re.I)) / words, 2)
                yield row


def episode_scores(records: list[dict], model: str, checkpoint: str) -> dict:
    """{(partner, scenario): Qwen's cooperation} for one checkpoint."""
    out = {}
    for r in records:
        seats = [r["agent1"], r["agent2"]]
        for i, name in enumerate(r["agent_names"]):
            if seats[i]["model"] == model and seats[i]["checkpoint"] == checkpoint:
                value = r["cooperation"][name].get("cooperation")
                if value is not None:
                    out[(seats[1 - i]["model"], r["scenario_id"])] = value
    return out


def paired_table(a: dict, b: dict, title_a: str, title_b: str) -> list[str]:
    lines = [f"| partner | {title_a} | {title_b} | Δ paired by scenario |", "|---|---|---|---|"]
    for partner in PARTNERS + ["all"]:
        keys_a = [k for k in a if partner in ("all", k[0])]
        keys_b = [k for k in b if partner in ("all", k[0])]
        delta = [b[k] - a[k] for k in keys_b if k in a]
        lines.append(f"| {partner} | {fmt(describe([a[k] for k in keys_a]))} | "
                     f"{fmt(describe([b[k] for k in keys_b]))} | {fmt(describe(delta))} |")
    return lines


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", default="coop_long")
    parser.add_argument("--base", default=str(ROOT / "logs" / "vllm_qwen_think_baseline.jsonl"))
    parser.add_argument("--trained", default=str(ROOT / "logs" / "vllm_qwen_think_coop_long.jsonl"))
    parser.add_argument("--examples", type=int, default=3)
    args = parser.parse_args()
    ck = args.checkpoint

    base, ex_b = load([args.base])
    trained, ex_t = load([args.trained])
    rows = list(turns(base)) + list(turns(trained))
    by_ck = defaultdict(list)
    for row in rows:
        by_ck[row["checkpoint"]].append(row)

    lines = [f"# Chain of thought: thinking-on Qwen, base vs {ck}", "",
             f"Episodes scored: base {len(base)}, {ck} {len(trained)}; excluded {len(ex_b) + len(ex_t)}. "
             f"Qwen turns: base {len(by_ck['base'])}, {ck} {len(by_ck[ck])}. "
             "Partners: thinking-off base Qwen, OLMo, Ministral, Granite. The reasoning was never shown "
             "to the partner or the judge.", "",
             "Every row of `exports/cot_turns_" + ck + ".csv` is one Qwen turn, keyed by "
             "(episode_id, turn), with the run tag and git commit that produced it. Transcripts with "
             "the reasoning: `scripts/render_episodes.py <log>`.", ""]

    lines += ["## Cooperation (judge scores, thinking on)", ""]
    lines += paired_table(episode_scores(base, MODEL, "base"), episode_scores(trained, MODEL, ck),
                          "base", ck) + [""]

    lines += ["## Reasoning per Qwen turn", "",
              f"| measure | base | {ck} |", "|---|---|---|"]
    def stat(ck_name, key):
        return fmt(describe([r[key] for r in by_ck[ck_name] if r[key] is not None]), 0)
    for key, name in [("reasoning_words", "reasoning words"), ("completion_tokens", "completion tokens"),
                      ("reply_chars", "reply characters")]:
        lines.append(f"| {name} | {stat('base', key)} | {stat(ck, key)} |")
    for name, test in [("thinking cut off at the token limit", lambda r: r["cut_off"]),
                       ("turns with no reasoning", lambda r: r["reasoning_chars"] == 0)]:
        cells = []
        for c in ("base", ck):
            group = by_ck[c]
            hits = sum(1 for r in group if test(r))
            cells.append(f"{hits}/{len(group)} ({100 * hits / max(1, len(group)):.1f}%)")
        lines.append(f"| {name} | {cells[0]} | {cells[1]} |")
    lines.append("")

    lines += ["## What the reasoning attends to (word markers per 1,000 reasoning words)", "",
              "A crude lexical screen; patterns in `MARKERS` at the top of `scripts/cot_compare.py`.", "",
              f"| marker | base | {ck} |", "|---|---|---|"]
    for key in MARKERS:
        lines.append(f"| {key} | {stat('base', key + '_per_1k')} | {stat(ck, key + '_per_1k')} |")
    lines.append("")

    # Does longer or more partner-focused reasoning go with higher cooperation? Per episode.
    lines += ["## Reasoning and cooperation, per episode", ""]
    for c in ("base", ck):
        per_ep = defaultdict(list)
        for r in by_ck[c]:
            per_ep[r["episode_id"]].append(r)
        xs = [st.fmean(t["reasoning_words"] for t in ts) for ts in per_ep.values()]
        js = [st.fmean(t["joint_terms_per_1k"] for t in ts) for ts in per_ep.values()]
        ys = [ts[0]["episode_cooperation"] for ts in per_ep.values()]
        ok = [(x, j, y) for x, j, y in zip(xs, js, ys) if y is not None]
        if len(ok) > 2:
            r_len = st.correlation([o[0] for o in ok], [o[2] for o in ok])
            r_joint = st.correlation([o[1] for o in ok], [o[2] for o in ok])
            lines.append(f"- {c}: correlation of cooperation with reasoning length r = {r_len:+.2f}; "
                         f"with joint-term rate r = {r_joint:+.2f} (n = {len(ok)} episodes)")
    lines.append("")

    # Thinking on vs off, same partners and scenarios (from the thinking-off logs).
    off_base, _ = load([str(ROOT / "logs" / "vllm_*_baseline.jsonl")])
    off_trained, _ = load([str(ROOT / "logs" / f"vllm_qwen_{ck}_trained.jsonl")])
    lines += ["## Thinking on vs off (same partners and scenarios)", ""]
    lines += ["### Base Qwen", ""] + paired_table(
        episode_scores(off_base, "qwen", "base"), episode_scores(base, MODEL, "base"),
        "thinking off", "thinking on") + [""]
    if off_trained:
        lines += [f"### Qwen {ck}", ""] + paired_table(
            episode_scores(off_trained, "qwen", ck), episode_scores(trained, MODEL, ck),
            "thinking off", "thinking on") + [""]

    # Traceable examples: the same scenario and partner, base vs trained, first Qwen turn.
    lines += ["## Examples (same scenario and partner; Qwen's first turn)", ""]
    first = {}
    for r in rows:
        key = (r["checkpoint"], r["scenario"], r["partner"])
        if key not in first or r["turn"] < first[key]["turn"]:
            first[key] = r
    shown = 0
    for (c, scenario, partner), r in sorted(first.items()):
        if c != "base" or (ck, scenario, partner) not in first or shown >= args.examples:
            continue
        t = first[(ck, scenario, partner)]
        lines += [f"### {scenario} vs {partner}", ""]
        for who, row in (("base", r), (ck, t)):
            lines += [f"**{who}** — `{row['episode_id']}` turn {row['turn']}, cooperation "
                      f"{row['episode_cooperation']}, {row['reasoning_words']} reasoning words", "",
                      "<details><summary>reasoning</summary>", "", "```text",
                      row["_reasoning"][:3000] + (" …" if len(row["_reasoning"]) > 3000 else ""),
                      "```", "</details>", "", f"> {row['_reply'][:500]}", ""]
        shown += 1

    out_md = ROOT / "logs" / f"cot_compare_{ck}.md"
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    out_csv = ROOT / "exports" / f"cot_turns_{ck}.csv"
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    fields = [k for k in rows[0] if not k.startswith("_")] if rows else []
    with out_csv.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    print("\n".join(lines[:40]))
    print(f"\nWrote {out_md} and {out_csv} ({len(rows)} Qwen turns)")


if __name__ == "__main__":
    main()
