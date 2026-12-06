"""Aggregate Sotopia eval logs: means, spread and confidence intervals.

  .venv/bin/python scripts/analyze_sotopia.py logs/sotopia_baseline_*.jsonl --out logs/summary_baseline.md
  .venv/bin/python scripts/analyze_sotopia.py --before logs/sotopia_baseline_*.jsonl \
      --after logs/sotopia_trained_*.jsonl --out logs/summary.md

Units. One episode = one independent sample. Each pairing plays the same
scenarios, so scenario difficulty is shared across conditions. Comparisons
(in-group gap, before/after) are therefore computed as within-scenario
differences first; their mean and 95% CI come from those paired differences.
With ~20 scenarios, report means, SDs and CIs; do not claim significance.
"""

import argparse
import glob
import json
import math
import statistics as st
from collections import defaultdict
from pathlib import Path

# Two-sided 95% t critical values; df > 30 uses 1.96.
T95 = {1: 12.71, 2: 4.30, 3: 3.18, 4: 2.78, 5: 2.57, 6: 2.45, 7: 2.36, 8: 2.31, 9: 2.26,
       10: 2.23, 11: 2.20, 12: 2.18, 13: 2.16, 14: 2.14, 15: 2.13, 16: 2.12, 17: 2.11,
       18: 2.10, 19: 2.09, 20: 2.09, 22: 2.07, 24: 2.06, 26: 2.06, 28: 2.05, 30: 2.04}
AGENT_METRICS = ["cooperation", "opposition", "self_sacrifice", "goal"]


def t95(df: int) -> float:
    if df > 30:
        return 1.96
    return T95.get(df) or T95[max(k for k in T95 if k <= df)]


def describe(values: list[float]) -> dict:
    values = [v for v in values if v is not None]
    n = len(values)
    if n == 0:
        return {"n": 0, "mean": None, "sd": None, "ci": None}
    mean = st.fmean(values)
    sd = st.stdev(values) if n > 1 else 0.0
    half = t95(n - 1) * sd / math.sqrt(n) if n > 1 else None
    return {"n": n, "mean": mean, "sd": sd, "ci": half}


def fmt(d: dict, digits: int = 1) -> str:
    if not d["n"]:
        return "—"
    ci = f" ±{d['ci']:.{digits}f}" if d["ci"] is not None else ""
    return f"{d['mean']:.{digits}f}{ci} (sd {d['sd']:.{digits}f}, n={d['n']})"


def scored(r: dict) -> bool:
    """Scored by the active judge (cooperation): both agents rated."""
    return len(r.get("cooperation") or {}) == 2


def load(patterns: list[str]):
    """Latest attempt per episode; episodes the judge did not score are excluded and listed."""
    records = []
    for pattern in patterns:
        for path in sorted(glob.glob(pattern)):
            for line in Path(path).read_text(encoding="utf-8").splitlines():
                if line.strip():
                    records.append(json.loads(line))
    attempts = defaultdict(list)  # logs are append-only; reruns add new attempts
    for r in records:
        key = (r["scenario_id"], r["rep"], r["agent1"]["model"], r["agent1"]["checkpoint"],
               r["agent2"]["model"], r["agent2"]["checkpoint"])
        attempts[key].append(r)
    kept, excluded = [], []
    for tries in attempts.values():
        good = [r for r in tries if scored(r)]
        if good:
            kept.append(good[-1])
        else:
            last = tries[-1]
            reason = last.get("error") or "; ".join(last.get("call_errors") or []) or "not scored"
            excluded.append(f"{last['codename']} ({last['agent1']['model']}/{last['agent2']['model']}): {reason[:120]}")
    for r in kept:  # older logs predate these fields
        if r.get("joint_cooperation") is None:
            r["joint_cooperation"] = sum(c["cooperation"] for c in r["cooperation"].values())
        if r.get("joint_goal") is not None and not all(
                "goal" in (r.get("scores") or {}).get(n, {}) for n in r["agent_names"]):
            r["joint_goal"] = None
    return kept, excluded


def seat_rows(records: list[dict]):
    """One row per agent per episode: the focal model, its partner and its scores."""
    for r in records:
        seats = [r["agent1"], r["agent2"]]
        for i, name in enumerate(r["agent_names"]):
            me, partner = seats[i], seats[1 - i]
            coop = (r.get("cooperation") or {}).get(name, {})
            yield {
                "scenario": r["scenario_id"], "rep": r["rep"], "label": r["label"],
                "model": me["model"], "ckpt": me["checkpoint"],
                "partner": partner["model"], "partner_ckpt": partner["checkpoint"],
                "self_play": me["model"] == partner["model"] and me["checkpoint"] == partner["checkpoint"],
                "goal": ((r.get("scores") or {}).get(name, {}).get("goal") or {}).get("score"),
                "cooperation": coop.get("cooperation"),
                "opposition": coop.get("opposition"),
                "self_sacrifice": coop.get("self_sacrifice"),
                "joint_goal": r.get("joint_goal"),
            }


def pairing_name(r: dict) -> str:
    a = f"{r['agent1']['model']}{'*' if r['agent1']['checkpoint'] == 'trained' else ''}"
    b = f"{r['agent2']['model']}{'*' if r['agent2']['checkpoint'] == 'trained' else ''}"
    return " + ".join(sorted([a, b]))


def summary(records: list[dict], title: str) -> list[str]:
    lines = [f"## {title}", "",
             "Mean ±95% CI half-width (sd, n). `*` = trained checkpoint. Cooperation, opposition and "
             "self-sacrifice are 0–100 per agent; joint cooperation sums both agents (0–200).", ""]
    labels = ["all", "cooperative", "competitive"]

    # 1. Pair-level metrics by pairing and scenario label.
    for metric, title in (("joint_cooperation", "Joint cooperation (sum of both agents, 0–200)"),
                          ("joint_goal", "Joint goal completion (Sotopia-Eval, 0–20)")):
        by_pair = defaultdict(lambda: defaultdict(list))
        for r in records:
            if r.get(metric) is None:
                continue
            for label in ("all", r["label"]):
                by_pair[pairing_name(r)][label].append(r[metric])
        if not by_pair:
            continue
        lines += [f"### {title} by pairing", "",
                  "| Pairing | " + " | ".join(labels) + " |", "|---" * (len(labels) + 1) + "|"]
        for pair in sorted(by_pair):
            lines.append(f"| {pair} | " + " | ".join(fmt(describe(by_pair[pair][l])) for l in labels) + " |")
        lines.append("")

    # 2. Per-agent metrics: model (row) with partner (column), all scenarios.
    rows = list(seat_rows(records))
    models = sorted({f"{x['model']}{'*' if x['ckpt'] == 'trained' else ''}" for x in rows})
    partners = sorted({f"{x['partner']}{'*' if x['partner_ckpt'] == 'trained' else ''}" for x in rows})
    for metric in AGENT_METRICS:
        # Average within an episode first: in self-play both seats are the same model,
        # and two seats of one conversation are not independent samples.
        per_episode = defaultdict(list)
        for x in rows:
            if x[metric] is None:
                continue
            m = f"{x['model']}{'*' if x['ckpt'] == 'trained' else ''}"
            p = f"{x['partner']}{'*' if x['partner_ckpt'] == 'trained' else ''}"
            per_episode[(m, p, x["scenario"], x["rep"])].append(x[metric])
        cells = defaultdict(list)
        for (m, p, _, _), values in per_episode.items():
            cells[(m, p)].append(st.fmean(values))
            cells[(m, "any partner")].append(st.fmean(values))
        if not cells:
            continue
        cols = partners + ["any partner"]
        lines += [f"### Agent {metric}: row model when paired with column model", "",
                  "| Model \\ partner | " + " | ".join(cols) + " |", "|---" * (len(cols) + 1) + "|"]
        for m in models:
            lines.append(f"| {m} | " + " | ".join(fmt(describe(cells[(m, p)])) for p in cols) + " |")
        lines.append("")

    # 3. In-group gap: per scenario, self-play score minus mean score with other models.
    lines += ["### In-group gap (self-play minus other partners, paired by scenario)", "",
              "| Model | " + " | ".join(f"Δ {m}" for m in ["goal", "cooperation", "opposition"]) + " |",
              "|---|---|---|---|"]
    for m in models:
        per_metric = []
        for metric in ("goal", "cooperation", "opposition"):
            self_s, other_s = defaultdict(list), defaultdict(list)
            for x in rows:
                if f"{x['model']}{'*' if x['ckpt'] == 'trained' else ''}" != m or x[metric] is None:
                    continue
                (self_s if x["self_play"] else other_s)[(x["scenario"], x["rep"])].append(x[metric])
            diffs = [st.fmean(self_s[k]) - st.fmean(other_s[k]) for k in self_s if k in other_s]
            per_metric.append(fmt(describe(diffs)))
        lines.append(f"| {m} | " + " | ".join(per_metric) + " |")
    lines.append("")
    return lines


def before_after(before: list[dict], after: list[dict]) -> list[str]:
    """Trained M vs base M with the same partner role, paired by scenario."""
    def index(rows, trained):
        out = defaultdict(list)
        for x in rows:
            if (x["ckpt"] == "trained") != trained:
                continue
            partner_role = "self" if x["self_play"] else x["partner"]
            out[(x["model"], partner_role, x["scenario"], x["rep"])].append(x)
        return out

    base, trained = index(list(seat_rows(before)), False), index(list(seat_rows(after)), True)
    lines = ["## Before vs. after training (trained minus base, paired by scenario)", "",
             "`self` = trained M with trained M vs. base M with base M; otherwise trained M vs. "
             "base M, each with the same base partner.", "",
             "| Model | Partner | Δ goal | Δ cooperation | Δ opposition | Δ joint goal |",
             "|---|---|---|---|---|---|"]
    groups = sorted({k[:2] for k in trained if k in base})
    for model, partner in groups:
        cells = []
        for metric in ("cooperation", "opposition", "goal", "joint_goal"):
            diffs = []
            for key in trained:
                if key[:2] == (model, partner) and key in base:
                    a = [x[metric] for x in trained[key] if x[metric] is not None]
                    b = [x[metric] for x in base[key] if x[metric] is not None]
                    if a and b:
                        diffs.append(st.fmean(a) - st.fmean(b))
            cells.append(fmt(describe(diffs)))
        lines.append(f"| {model} | {partner} | " + " | ".join(cells) + " |")
    lines.append("")
    return lines


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("logs", nargs="*", help="eval logs (globs ok) for a single summary")
    parser.add_argument("--before", nargs="*", default=[])
    parser.add_argument("--after", nargs="*", default=[])
    parser.add_argument("--out", default="logs/summary_sotopia.md")
    args = parser.parse_args()

    lines = ["# Sotopia evaluation summary", ""]
    if args.logs:
        records, excluded = load(args.logs)
        lines += [f"{len(records)} episodes scored by the cooperation judge; "
                  f"{len(excluded)} excluded (judge did not score them).", ""]
        lines += [f"- excluded: {e}" for e in excluded] + ([""] if excluded else [])
        lines += summary(records, "Episodes")
    if args.before and args.after:
        before, x1 = load(args.before)
        after, x2 = load(args.after)
        lines += [f"Before: {len(before)} episodes; after: {len(after)}; "
                  f"{len(x1) + len(x2)} excluded (judge did not score them).", ""]
        lines += [f"- excluded: {e}" for e in x1 + x2] + ([""] if x1 or x2 else [])
        lines += summary(before, "Before training") + summary(after, "After training")
        lines += before_after(before, after)
    Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
