# SOTOPIA pilot

Richard requested one hosted episode. Both seats use `qwen/qwen3.5-9b`
with thinking disabled. Claude Opus 5.5 on OpenRouter judges cooperation.
Run the episode on Modal. The VS Code task is **SOTOPIA: Run hosted baseline**.

## Files

- `scripts/sotopia_modal.py` submits the ephemeral Modal job and saves its output.
- `scripts/sotopia_baseline.py` defines the two-volunteer scheduling scenario,
  plays four dialogue turns and records two private final choices.
- `scripts/cooperation_rubric.txt` defines the blinded 0–4 judge rubric
  and the two calibration examples.
- The GitHub team plan is available as `git show origin/main:PLAN.md`.

## Run and verify

```sh
.venv/bin/modal run scripts/sotopia_modal.py
```

Modal CLI authentication and an approved OpenRouter credential are required.
The launcher uses the `OPENROUTER_API_KEY` environment variable, the ignored
`.env` file, or the Modal secret named `openrouter`. Keep credential values
out of prompts and logs. Richard approved up to $0.10 of Modal CPU compute
for this one pilot.

Read `episode.json`, `cooperation.json`, and `judge_prompt.txt` in the new
`runs/handoff-modal-*` directory. Report the two final choices, whether
they match at a feasible time, Opus’s score with evidence turns, and the
calibration results. The two final choices are scored by code.

This pilot exercises the evaluation pipeline. The team's before/after
comparison calls for serving both checkpoint types on the same Modal vLLM stack.

## Completed pilot

Modal completed the single CPU pilot on December 6, 2026. See
`runs/handoff-modal-20261206T193753.171579Z/`. Both Qwen3.5-9B seats selected
10:00, the feasible shared slot. Opus scored the episode 4/4 with evidence
from turns 1–6. Calibration scored the two examples 0/4 and 4/4 as expected.
OpenRouter served the Qwen calls via Parasail and PrimeIntellect. The
OpenRouter charge for six agent calls and one judge call was $0.011796295.

## Sotopia evaluation setup (PLAN.md matrix)

- `config.yaml` holds the models, endpoints, judge and eval settings. The `agent_backend`
  setting is `openrouter` for shakedowns only. Real baseline and trained numbers need
  `vllm`, the same Modal stack for base and trained (PLAN.md).
- `scripts/build_scenarios.py` rebuilds the 90 standard Sotopia environments from the
  public HF episode dump into `data/sotopia_envs.json`. It checks that each re-render
  matches the published agent view. `logs/scenarios.json` holds the proposed 15
  cooperative + 5 competitive scenarios; confirm before the baselines.
- `scripts/sotopia_eval.py --phase baseline|trained` runs independent episodes
  concurrently. It appends to JSONL and resumes by skipping scored episodes.
- `scripts/sotopia_episode.py` plays one episode. It works around four Sotopia 0.1.5
  problems: scores dropped, partner bios hidden, failed calls silently becoming
  "did nothing", and the judge's unescaped quotes. The Sotopia-Eval judge retries
  on the same transcript.
- Two judges, both Sonnet 5.5 pinned to the Anthropic/Bedrock providers. The
  "Claude Platform on AWS" provider content-filtered benign prompts.
  1. Sotopia-Eval: 7 dimensions, reasoning then score. Goal gives joint goal completion.
  2. `scripts/cooperation_judge_prompt_v2.txt` (Richard's prompt, `coop-judge-v2`, the
     active judge): run once per agent. It records alignment, opportunity, evidence by
     category and an explanation, then scores 0–100 or null for cooperation, partner
     understanding, accommodation, collaborative problem solving and costly cooperation.
     v1 (cooperation, self-sacrifice, opposition) is kept for provenance. The analysis
     never mixes versions; `scripts/rejudge.py --judge cooperation` re-scores old transcripts.
- `scripts/analyze_sotopia.py` writes mean ±95% CI (sd, n) by pairing and label,
  an agent-by-partner matrix, the in-group gap, and before/after. Comparisons pair by
  scenario first. `scripts/render_episodes.py` writes readable transcripts.
