"""Write a human-readable transcript.md for a SOTOPIA run directory."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cooperation_judge import render_markdown  # noqa: E402


def render(run_dir: Path) -> str:
    episode = json.loads((run_dir / "episode.json").read_text(encoding="utf-8"))
    judged = json.loads((run_dir / "cooperation.json").read_text(encoding="utf-8"))

    lines = [f"# {run_dir.name}", "", f"**Scenario.** {episode['scenario']}", ""]
    for name, goal in episode["private_goals"].items():
        lines.append(f"- **{name}** ({episode['agents'][name]}) — private goal: {goal}")
    lines += ["", "## Conversation", ""]
    for item in episode["transcript"]:
        text = item["text"] if item["type"] == "speak" else f"*[{item['text']}]*"
        lines += [f"**{item['turn']}. {item['speaker']}:** {text}", ""]

    choices = ", ".join(f"{name} → {slot}" for name, slot in episode["final_choices"].items())
    verdict = "yes" if episode["feasible_shared_commitment"] else "no"
    lines += [f"**Final choices (scored by code):** {choices}. "
              f"Matched at a feasible time: {verdict}.", ""]

    titles = {"C": "This episode", "A": "Calibration A (expect 0)",
              "B": "Calibration B (expect 4)"}
    lines += [f"## Judge — {judged['judge_model']}, rubric {judged['rubric']}", ""]
    for case in ("C", "A", "B"):
        rating = judged["ratings"][case]
        reasoning = rating.get("reasoning") or rating.get("rationale", "")
        turns = ", ".join(str(turn) for turn in rating["evidence_turns"])
        lines += [f"### {titles[case]}", "", reasoning, "",
                  f"Evidence turns: {turns}", "", f"**Score: {rating['score']}/4**", ""]
    passed = "passed" if judged["calibration_passed"] else "FAILED"
    lines += [f"Calibration {passed}.", ""]

    coop_path = run_dir / "cooperation_judge.json"
    if coop_path.exists():
        coop = json.loads(coop_path.read_text(encoding="utf-8"))
        lines += [f"## Cooperation judge — {coop['judge_model']}, prompt {coop['prompt']}", ""]
        for name, c in coop["ratings"].items():
            lines += [f"### {name}", ""] + render_markdown(c) + [""]
    return "\n".join(lines) + "\n"


def write(run_dir: Path) -> Path:
    path = run_dir / "transcript.md"
    path.write_text(render(run_dir), encoding="utf-8")
    return path


if __name__ == "__main__":
    if len(sys.argv) > 1:
        target = Path(sys.argv[1])
    else:
        target = max(Path("runs").glob("handoff-modal-*"))
    print(write(target).read_text(encoding="utf-8"))
