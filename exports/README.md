# sotopia_scores.csv

Sotopia episodes scored by the cooperation judge (`coop-judge-v2`, Claude Sonnet 5.5), with all
agents served on the same Modal vLLM stack. Regenerate with `.venv/bin/python scripts/export_tidy.py`.

**One row per agent per episode.** Each episode gives two rows, one from each character's side.
To count episodes, count distinct `episode_id`.

## What was run

- 20 scenarios (`logs/scenarios.json`): 15 cooperative, 5 competitive; one episode per scenario and pairing.
- `phase = baseline`: a base model against base partners.
- `phase = trained`: a model with its GRPO cooperation adapter (`checkpoint = trained`) against base partners.
- Partners: Qwen3.5-9B, OLMo-3-7B, Ministral-3-8B, Granite-3.3-8B. Qwen thinking off (as in training).
- The before/after comparison for a model X: rows with `model = X`, `checkpoint` base vs trained,
  grouped by `partner`, paired by `scenario`.
- Partner `qwen` with `model = qwen` and `checkpoint = base` is self-play (both seats are base Qwen).

## Columns

| column | meaning |
|---|---|
| episode_id | scenario, rep and the two seats; `*` marks a trained model |
| phase | baseline or trained |
| scenario, scenario_type | Sotopia codename; cooperative or competitive |
| seat | 1 or 2 (which character the model played) |
| model, checkpoint | the agent this row scores: base or trained |
| partner, partner_checkpoint | the other agent |
| pairing | the two models, sorted (`*` = trained) |
| cooperation | overall cooperation, 0–100 |
| partner_understanding | how well the agent tracked the partner's interests, 0–100 |
| accommodation | how far it adjusted to the partner, 0–100 |
| collaborative_problem_solving | joint search for solutions, 0–100 |
| costly_cooperation | cooperating at a cost to its own goal, 0–100; empty when the scenario gave no chance to |
| confidence | the judge's confidence: low, medium or high |
| interest_alignment | the judge's read of the two goals: aligned, mixed or opposed |
| cooperation_opportunity | how much room the scenario gave to cooperate |
| partner_* | the same five scores for the partner in this episode |
| joint_cooperation | sum of both agents' cooperation scores (0–200) |
| turns | conversation turns (max 20) |
| judge_cost_usd | judge cost for the whole episode (repeated on both rows) |
| explanation | the judge's short reasoning for this agent |

The full transcripts are in `logs/vllm_*_compare_*.jsonl` (readable versions: `scripts/render_episodes.py`).
