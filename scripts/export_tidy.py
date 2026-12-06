"""Export scored Sotopia episodes as one tidy CSV for plotting elsewhere.

  .venv/bin/python scripts/export_tidy.py            # all logs/vllm_*.jsonl -> exports/

One row per agent per episode (each episode gives two rows). Only episodes scored by the
current cooperation judge (coop-judge-v2) on the Modal vLLM stack; an episode logged in
more than one file appears once. See exports/README.md for the columns.
"""

import argparse
import csv
import glob
from pathlib import Path

from analyze_sotopia import load
from cooperation_judge import SCORE_FIELDS

ROOT = Path(__file__).resolve().parent.parent
COLUMNS = ["episode_id", "phase", "scenario", "scenario_type", "seat",
           "model", "checkpoint", "partner", "partner_checkpoint", "pairing",
           *SCORE_FIELDS, "confidence", "interest_alignment", "cooperation_opportunity",
           *[f"partner_{f}" for f in SCORE_FIELDS],
           "joint_cooperation", "turns", "judge_cost_usd", "explanation"]


def rows(records: list[dict]):
    for r in records:
        seats = [r["agent1"], r["agent2"]]
        label = lambda s: s["model"] + ("*" if s["checkpoint"] == "trained" else "")
        pairing = " vs ".join(sorted(label(s) for s in seats))
        episode_id = f"{r['codename']}|{r['rep']}|{label(seats[0])}|{label(seats[1])}"
        for i, name in enumerate(r["agent_names"]):
            me, other = seats[i], seats[1 - i]
            mine = r["cooperation"][name]
            theirs = r["cooperation"][r["agent_names"][1 - i]]
            yield {
                "episode_id": episode_id, "phase": r["phase"], "scenario": r["codename"],
                "scenario_type": r["label"], "seat": i + 1,
                "model": me["model"], "checkpoint": me["checkpoint"],
                "partner": other["model"], "partner_checkpoint": other["checkpoint"],
                "pairing": pairing,
                **{f: mine.get(f) for f in SCORE_FIELDS},
                "confidence": mine.get("confidence"),
                "interest_alignment": mine.get("interest_alignment"),
                "cooperation_opportunity": mine.get("cooperation_opportunity"),
                **{f"partner_{f}": theirs.get(f) for f in SCORE_FIELDS},
                "joint_cooperation": r.get("joint_cooperation"),
                "turns": len(r["transcript"]),
                "judge_cost_usd": round(r.get("cost_usd") or 0, 4),
                "explanation": mine.get("explanation"),
            }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("logs", nargs="*", default=[str(ROOT / "logs" / "vllm_*.jsonl")])
    parser.add_argument("--out", default=str(ROOT / "exports" / "sotopia_scores.csv"))
    args = parser.parse_args()
    records, excluded = load(args.logs)
    records = [r for r in records if r.get("agent_backend") == "vllm"]
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    table = sorted(rows(records), key=lambda x: (x["model"], x["checkpoint"], x["partner"], x["scenario"]))
    with out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(table)
    print(f"{len(records)} episodes -> {len(table)} rows in {out}; {len(excluded)} unscored excluded")
    print("files:", ", ".join(Path(p).name for pattern in args.logs for p in sorted(glob.glob(pattern))))


if __name__ == "__main__":
    main()
