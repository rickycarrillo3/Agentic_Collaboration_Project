"""Base vs trained model (default Qwen) against each base partner, from a --phase compare run.

  .venv/bin/python scripts/qwen_compare.py logs/vllm_qwen_compare_baseline.jsonl \
      logs/vllm_qwen_compare_trained.jsonl --out logs/qwen_compare.md
  .venv/bin/python scripts/qwen_compare.py logs/vllm_olmo_compare_baseline.jsonl \
      logs/vllm_olmo_compare_trained.jsonl --model olmo --out logs/olmo_compare.md

For each partner, Qwen's own judge scores (and the partner's) are averaged per episode
(self-play base Qwen averages its two seats), then summarised as mean ±95% CI. The change
is paired by scenario: trained minus base on the same scenario and partner.
"""

import argparse
import json
import statistics as st
from collections import defaultdict
from pathlib import Path

from analyze_sotopia import SCORE_FIELDS, describe, fmt, load, seat_rows

PARTNERS = ["qwen", "olmo", "ministral", "granite"]


def per_episode(rows: list[dict], ckpt: str, field: str, side: str, model: str) -> dict:
    """{(partner, scenario): score} for Qwen at ckpt (side='self') or its partner (side='partner')."""
    acc = defaultdict(list)
    for r in rows:
        if r["model"] != model or r["ckpt"] != ckpt:
            continue
        partner = r["partner"]
        if side == "self":
            value = r[field]
        else:  # the partner's score in the same episode: find the other seat
            value = r["_other"][field]
        if value is not None:
            acc[(partner, r["scenario"])].append(value)
    return {k: st.fmean(v) for k, v in acc.items()}


def rows_with_other(records: list[dict]) -> list[dict]:
    rows = list(seat_rows(records))
    by_episode = defaultdict(list)
    for r in rows:
        by_episode[(r["scenario"], r["rep"], r["model"], r["ckpt"], r["partner"], r["partner_ckpt"])].append(r)
    for r in rows:
        twin = by_episode[(r["scenario"], r["rep"], r["partner"], r["partner_ckpt"], r["model"], r["ckpt"])]
        r["_other"] = next((t for t in twin if t["seat"] != r["seat"]), twin[0])
    return rows


def compare(before: list[dict], after: list[dict], field: str, side: str, model: str,
            checkpoint: str = "trained") -> list[dict]:
    b = per_episode(before, "base", field, side, model)
    a = per_episode(after, checkpoint, field, side, model)
    out = []
    for partner in PARTNERS + ["all"]:
        keys_b = [k for k in b if partner in ("all", k[0])]
        keys_a = [k for k in a if partner in ("all", k[0])]
        paired = [a[k] - b[k] for k in keys_a if k in b]
        out.append({"partner": partner, "base": describe([b[k] for k in keys_b]),
                    "trained": describe([a[k] for k in keys_a]), "delta": describe(paired)})
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("--model", default="qwen", help="the model whose adapter was evaluated")
    parser.add_argument("--checkpoint", default="trained", help="adapter name (e.g. coop_long)")
    parser.add_argument("--out", default="logs/qwen_compare.md")
    args = parser.parse_args()
    before_records, ex_b = load([args.before])
    after_records, ex_a = load([args.after])
    before, after = rows_with_other(before_records), rows_with_other(after_records)

    M = args.model if args.checkpoint == "trained" else f"{args.model} ({args.checkpoint})"
    lines = [f"# Base vs trained {M} (coop-judge-v2)", "",
             f"Episodes scored: base {len(before_records)}, trained {len(after_records)}; "
             f"excluded {len(ex_b) + len(ex_a)}.", ""]
    data = {}
    for side in ("self", "partner"):
        who = f"{M}'s own scores" if side == "self" else "The partner's scores (does the partner cooperate more?)"
        lines += [f"## {who}", ""]
        for field in SCORE_FIELDS:
            res = compare(before, after, field, side, args.model, args.checkpoint)
            data[f"{side}:{field}"] = res
            lines += [f"### {field}", "", f"| partner | base {args.model} | {args.model} {args.checkpoint} | Δ paired by scenario |",
                      "|---|---|---|---|"]
            lines += [f"| {r['partner']} | {fmt(r['base'])} | {fmt(r['trained'])} | {fmt(r['delta'])} |"
                      for r in res]
            lines.append("")
    if ex_b or ex_a:
        lines += ["## Excluded", ""] + [f"- {e}" for e in ex_b + ex_a]
    Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    Path(args.out).with_suffix(".json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    print("\n".join(lines[:40]))
    print(f"\nWrote {args.out}")


if __name__ == "__main__":
    main()
