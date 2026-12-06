# Next steps

Status as of 2026-12-06. The full design is in [PLAN.md](PLAN.md).

## Done

- **PD game.** `pilot/pd_env.py` covers framings, payoffs, parsing and the reward. All prompt text lives in `pilot/prompts.py`.
- **Two RL environments.** `pilot/episodes.py` plays both, against the current policy:
  - **one-shot:** one decision, no history, scored right away.
  - **multi-turn:** k turns, with k random and hidden (default 5–10). After each turn both players see both choices and both payoffs. Score = mean over the turns.
- **Trainer.** `pilot/train_grpo.py` runs GRPO + LoRA on Modal. It includes the stopping rule and the manipulation check.
- **Run picker.** `pilot/config_ui.py` and `pilot/web/run_picker.html`: choose model × environment × condition and the hyperparameters, then save `pilot/runs/<name>.json`.
- **Model list.** `pilot/models.json`, with verified Hugging Face IDs.
- **Local tests pass:** `python3 pilot/test_pd_env.py`.
- **Selfish Qwen control queued** (2026-12-06): `pilot/runs/short2-qwen-selfish.json`, λ=0, same dose as the short2 coop run. Results go to `pilot/logs/train/short2/qwen3.5-9b_selfish_oneshot/`. It waits for the GPU behind the Sotopia base eval.

## How to start the runs

```
pip install modal                                # once
# add HF_TOKEN=... to .env (needed for Llama; accept its license on Hugging Face first)
set -a; source .env; set +a                      # exports the Modal token + HF_TOKEN
python3 pilot/config_ui.py                       # open the printed URL, tick runs, Save
modal run pilot/train_grpo.py --config pilot/runs/<name>.json
```

Re-running the same command skips finished runs. Logs go to `pilot/logs/train/<config>/<run>/`.

## Next steps, in order

1. **First result in 30 minutes (do this first).** In the picker, click **Results in 30 min**, then Save and run. It selects one run (Qwen3.5-9B, one-shot, cooperative) with a short schedule: max 60 steps, an 8-min training cap, stop after 10 steps at 95% cooperation, 600 prompts, smaller checks. Rough timeline on 1 GPU: image build ~6 min (first launch only) + model load ~5 min + training ≤ 8 min + trained check ~4 min + base check ~5 min ≈ 28 min. Nothing has run on a GPU yet, so this doubles as the smoke test: mismatches with the TRL 1.19 / vLLM 0.34 API (the experimental `rollout_func`, `GRPOConfig` fields, vision-language model loading) show up in the first minutes. If Qwen3.5-9B fails on loading, fall back to the `smoke` model (Qwen3.5-0.8B) to debug cheaply.
2. **Fix whatever the smoke run breaks.** Check `pilot/logs/train/<config>/*/error.txt` and `summary.json` (`dropped_args` lists any config keys TRL ignored).
3. **Fix the OpenRouter key name.** `.env` has `OPENROUTER_KEY`, but the Sotopia judge (litellm) expects `OPENROUTER_API_KEY`.
4. **Add `HF_TOKEN` to `.env`** if Llama stays in. Accept its license on Hugging Face first.
5. **Decide how many runs fit.** The Modal token allows **1 GPU at a time**, so runs queue one after another. The default selection (12 runs) will not fit the 75-min training window. Either ask the organizers for a higher limit, or start with the "Qwen only" preset and add models after.
6. **First real runs.** Qwen coop + selfish, in both environments. Watch `rewards/coop/mean` climb (coop runs) or fall (selfish) in `metrics.jsonl`.
7. **Sotopia (S1/S2, in parallel with training).** Install Sotopia + Redis, connect the judge, run a test episode, pick the 15 cooperative + 5 competitive scenarios, write `sotopia_eval.py`, run the baselines (PLAN.md Step 2).
8. **Not built yet:**
   - `train_rft_fallback.py` (the rejection-sampling SFT fallback)
   - `sotopia_eval.py`
   - `analyze.py`
   - vLLM serving of the trained adapters for Sotopia

## Open questions

- Is the multi-turn reward (the mean over turns, given at the end of the episode) what we want? Or should each turn be credited separately?
- Should the opponent stay the current policy, or do we also want a frozen-base opponent later?
