"""Write a readable Markdown view of a Sotopia eval log: transcript, then the judge.

  .venv/bin/python scripts/render_episodes.py logs/sotopia_baseline_S1.jsonl [--max 20]
Writes <log>.md next to the log.
"""

import argparse
import json
from pathlib import Path

ORDER = ["goal", "believability", "relationship", "knowledge", "secret",
         "social_rules", "financial_and_material_benefits"]
RANGES = {"goal": "0–10", "believability": "0–10", "relationship": "−5–5", "knowledge": "0–10",
          "secret": "−10–0", "social_rules": "−10–0", "financial_and_material_benefits": "−5–5"}


def render(record: dict) -> list[str]:
    a1, a2 = record["agent1"], record["agent2"]
    head = (f"## {record['codename']} ({record['label']}) — "
            f"{a1['model']}/{a1['checkpoint']} vs {a2['model']}/{a2['checkpoint']}, rep {record['rep']}")
    if not record.get("judge_complete"):
        problem = record.get("error") or "; ".join(record.get("call_errors") or []) or "judge output incomplete"
        return [head, "", f"**Failed:** {problem}", ""]
    names = record["agent_names"]
    lines = [head, "", f"Seats: {names[0]} = {a1['model']}, {names[1]} = {a2['model']}. "
             f"Ended: {record.get('termination', '').strip()}", "", "### Conversation", ""]
    for item in record["transcript"]:
        text = item["text"] if item["type"] == "speak" else f"*[{item['type']}: {item['text']}]*"
        lines += [f"**{item['turn']}. {item['speaker']}:** {text}", ""]
    lines += ["### Judge", ""]
    for name in names:
        lines += [f"**{name}**", ""]
        for dim in ORDER:
            entry = record["scores"][name].get(dim)
            if entry:
                lines += [f"- *{dim}* — {entry['reasoning'].strip()} **Score: {entry['score']}** ({RANGES[dim]})"]
        lines.append("")
    lines += [f"**Joint goal completion: {record['joint_goal']} / 20**", ""]
    if record.get("cooperation"):
        lines += ["### Cooperation judge", ""]
        for name in names:
            c = record["cooperation"].get(name)
            if not c:
                continue
            lines += [f"**{name}**", "", f"- *Goal required helping?* {c['goal_required_helping']}",
                      f"- *Partner's apparent needs:* {c['partner_apparent_needs']}"]
            for kind in ("helped", "conceded", "opposed"):
                items = c["evidence"][kind]
                lines.append(f"- *{kind.capitalize()}:* " + ("; ".join(items) if items else "none"))
            for con in c["concessions"]:
                lines.append(f"- *Concession, turn {con['turn']} — {con['label']}:* {con['explanation']}")
            if c.get("turn_issues"):
                lines.append(f"- ⚠ citation check: {'; '.join(c['turn_issues'])}")
            lines += ["", f"**Cooperation {c['cooperation']} · Self-sacrifice {c['self_sacrifice']} · "
                          f"Opposition {c['opposition']}** (0–100, confidence {c['confidence']})", ""]
    return lines


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("log")
    parser.add_argument("--max", type=int, default=0, help="only the first N episodes")
    args = parser.parse_args()
    path = Path(args.log)
    records = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]
    if args.max:
        records = records[: args.max]
    lines = [f"# {path.name}: {len(records)} episodes", ""]
    for record in records:
        lines += render(record)
    out = path.with_suffix(".md")
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
