# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A 3.5-hour hackathon research pilot. Several open ~8B models are trained with RL (GRPO + LoRA) to cooperate in an action-only Prisoner's Dilemma (PD). The question is whether the change carries over to collaboration in Sotopia, measured as a pairwise model × model matrix before and after training. `PLAN.md` is the full design: goals, predictions, team roles and timeline. Read it before making design changes. `NEXT_STEPS.md` tracks current status and the ordered to-do list. Keep it updated when you finish or change something on it. Priority from PLAN.md: working and simple over complete.

## Commands

```
python3 pilot/test_pd_env.py                                   # all tests (pytest is not installed; plain asserts)
cd pilot && python3 -c "import test_pd_env as t; t.test_reward()"   # one test

set -a; source .env; set +a                                    # Modal token, OpenRouter key, HF_TOKEN
python3 pilot/config_ui.py                                     # local pages: run picker at /, plus /web/episode_viewer.html, /web/policy_explainer.html
modal run pilot/train_grpo.py --config pilot/runs/<name>.json  # train + manipulation checks on Modal (needs `pip install modal`)
```

Re-running the same `modal run` skips runs that already have `pilot/logs/train/<config>/<run_id>/summary.json`. A run ID is `<model>_<condition>_<env>`, e.g. `qwen3.5-9b_coop_oneshot`.

## Architecture

Everything that defines the game is pure Python and runs locally. Only `train_grpo.py` needs Modal and a GPU.

- **`prompts.py`** holds every piece of prompt text. **`pd_env.py`** holds the game logic: `sample_framing` (random story, labels, label order, payoffs, player names; `split="heldout"` gives the held-out "neighbors" story with invest/hold, which training must never see), `build_prompt`, `turn_result`, `parse_action` (exactly one `ACTION: <label>` line, otherwise invalid) and `reward` = (own + λ·partner) / ((1+λ)·T), with −1 for an invalid reply. λ=1 is the cooperative run; λ=0 is the selfish control (Qwen only).
- **`episodes.play()`** is the single code path for both environments: one-shot (k=1) and multi-turn (k hidden, drawn from [k_min, k_max]). The same policy plays both seats with the same prompt template (neither seat knows who the other is). In training (`both_seats=True`) both seats are trained, each weighted by its own reward, so one game fills two GRPO slots and `num_generations` must be even. Each turn the environment writes `ACTION:` and the model only writes the label. It works on **token ids only**: the model's reply is cut at its first newline, the environment's turn text is encoded and appended, and nothing is re-rendered through the chat template. `env_mask` marks which completion tokens get gradients: only the model's own labels (the `ACTION:` prefix and turn results are masked). An invalid reply is played as a defect. The policy, tokenizer and renderer are passed in as functions, so tests drive `play()` with a fake character-level tokenizer and scripted replies. Each returned episode also carries `framing`, `player_id`, `prompts` and `turns` (both seats' raw text and actions, per turn) for the episode viewer.
- **`train_grpo.py`** (Modal app `pd-grpo`, volume `pd-pilot` mounted at `/vol`, one H100 per function):
  - `train` uses TRL's experimental `rollout_func`: it plays episodes with the colocated vLLM engine (synced to the current policy) through `play()`, then returns token ids, logprobs and `env_mask`. Weight-0 reward functions exist only so TRL logs the coop, invalid and partner-coop rates. A `StopRule` callback applies PLAN.md's equal-dose stopping rule (target coop rate held for `patience` steps, or the max-minutes cap).
  - `manip_check` runs self-play with vLLM on one-shot training framings, one-shot held-out framings and multi-turn games, once for the base model (cached per model) and once per trained adapter.
  - `main` runs locally: it launches every pending run and base check in threads, then copies results into `pilot/logs/`.
  - Library versions are pinned in the image: TRL 1.19, vLLM 0.34, PEFT 0.22. GRPOConfig keys this TRL version doesn't know are dropped with a warning and recorded in `summary.json` as `dropped_args`.
- **Configuration:** `models.json` is the model registry: HF id, `short` name, priority, and `chat_template_kwargs`. Qwen3.5 must have thinking turned off there. The run picker (`config_ui.py` + `web/run_picker.html`) writes run configs to `pilot/runs/<name>.json` and never overwrites one. Each config holds the runs (model × condition × env, with λ) and the `train`, `stop`, `env` and `eval` sections. PLAN.md mentions a `config.yaml`, but it doesn't exist: the run JSONs plus `models.json` fill that role.
- **Logs:** under `pilot/logs/`: `train/<config>/<run_id>/` holds `summary.json`, `metrics.jsonl`, `manip_check.json` and, if the run failed, `error.txt`. `base/<model>_.../manip_check.json` holds the base model's check. Adapters live on the Modal volume under `/vol/adapters/<config>/<run_id>/final`.
- **`web/`** holds static pages served by `config_ui.py`, which also serves `pilot/logs/`. The episode viewer loads JSONL files of `play()` episodes from the file picker, by drag and drop, or with `?src=/logs/<path>.jsonl`.

## Constraints

- The Modal token allows **one GPU at a time**, so runs queue one after another. GPU minutes are the bottleneck.
- PD is action-only: players never talk. Sotopia (not built yet: `sotopia_eval.py`, `analyze.py`, `train_rft_fallback.py`) is the only evaluation of collaboration.
- Never let the held-out story or labels into training data. The manipulation check depends on them being unseen.
- Nothing has run on a GPU yet. The TRL/vLLM integration (`rollout_func`, GRPOConfig fields, loading the vision-language checkpoints) is unverified until the smoke run (`smoke` model in `models.json`).
