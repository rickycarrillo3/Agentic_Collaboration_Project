# Agentic_Collaboration_Project


## SOTOPIA baseline

SOTOPIA runs on Modal. OpenRouter runs both Qwen3.5-9B agents and scores
the transcript with Claude Opus 5.5.

1. Install the project dependencies with `bash scripts/setup_sotopia.sh`.
2. Link your team’s Modal workspace with `.venv/bin/modal setup`.
3. Set `OPENROUTER_API_KEY` in the ignored `.env` file or use a Modal secret
   named `openrouter` with that key. For a different secret, pass `--secret-name`.

Run **SOTOPIA: Run hosted baseline** in VS Code or submit from the project
terminal:

```sh
.venv/bin/modal run scripts/sotopia_modal.py
```

The pilot uses one fictional supplies handoff. Each volunteer sees their own
schedule and preferred time. They take four turns talking, then each picks a
final time without seeing the other’s choice. To pick a different OpenRouter
model for both seats, pass `--model PROVIDER/MODEL` to the Modal command.

The command saves a new directory under `runs/` with three files:

- `episode.json` records the exact models and providers, transcript, both
  final choices, and whether the choices match at a feasible time.
- `judge_prompt.txt` contains the blinded transcript, rubric, and two
  sanity-check examples.
- `cooperation.json` records Opus’s 0–4 score, the turns it cites, the
  sanity-check scores, and OpenRouter usage. Case C is the live episode.

The rule-based result measures agreement inside the simulation. The judge
scores the behavior that led there. One episode checks the scoring pipeline.
