# Episode logs (raw data)

One JSON object per line = one Sotopia episode: both agents' settings, the full transcript
(with Qwen's hidden reasoning per turn when thinking is on), the cooperation judge's scores and
explanations (`coop-judge-v2`), costs, and (newer runs) a `provenance` block: git commit, config
hash, run tag, vLLM version, judge prompt, command line.

| file | what |
|---|---|
| `vllm_qwen_compare_{baseline,trained}.jsonl` | base Qwen vs trained Qwen (short2 one-shot adapter), thinking off |
| `vllm_olmo_compare_{baseline,trained}.jsonl` | base vs trained OLMo |
| `vllm_ministral_compare_{baseline,trained}.jsonl` | base vs trained Ministral; also the Ministral/Granite baseline pairs |
| `vllm_granite_compare_trained.jsonl` | trained Granite vs the four bases |
| `vllm_qwen_coop_long_trained.jsonl` | Qwen `coop_long` (long1 multi-turn adapter) vs the four bases, thinking off |
| `vllm_qwen_think_{baseline,coop_long}.jsonl` | thinking-on Qwen, base and `coop_long`, vs thinking-off bases |
| `sotopia_shakedown_openrouter*.jsonl` | early OpenRouter shakedown (judge v1; not mixed into the analysis) |
| `preflight_*.jsonl`, `smoke*.jsonl`, `rejudge_v2_test.jsonl` | pipeline checks |

All `vllm_*` episodes ran on the same Modal vLLM stack. An episode can appear in more than one
file (reused baselines); the analysis keeps one per (scenario, rep, seats, checkpoints).
Analysis: `scripts/analyze_sotopia.py`, `scripts/qwen_compare.py`, `scripts/cot_compare.py`;
flat table: `exports/sotopia_scores.csv`; readable transcripts: `scripts/render_episodes.py <log>`.
