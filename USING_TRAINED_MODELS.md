# Using the RL-trained models in Sotopia

The PD-trained models are **LoRA adapters** (rank 16) on the Modal volume `pd-pilot`, in our shared workspace. Serve one vLLM server with the base model and the adapter: Sotopia then chooses base or trained by model name, which gives the before/after comparison.

## What's there

| Model name to serve | Base checkpoint | Adapter path on the volume | Training run |
|---|---|---|---|
| `qwen-pd-coop` | `Qwen/Qwen3.5-9B` | `/vol/adapters/short2/qwen3.5-9b_coop_oneshot/final` | one-shot PD, cooperative reward (λ=1), 13 steps |
| `olmo-pd-coop` | `allenai/Olmo-3-7B-Instruct` | `/vol/adapters/short2/olmo3-7b_coop_oneshot/final` | one-shot PD, cooperative reward (λ=1), 19 steps |

The base weights are already cached on the same volume under `/vol/hf`. Set `HF_HOME=/vol/hf` to skip the download.

What the training did, measured by self-play on PD games (results: `pilot/logs/train/short2/results.md`):

| Model | Check | Coop before | Coop after |
|---|---|---|---|
| Qwen3.5-9B | one-shot, training stories | 0.675 | 1.00 |
| | one-shot, held-out story | 0.40 | 0.90 |
| | multi-turn | 0.59 | 1.00 |
| OLMo-3-7B | one-shot, training stories | 0.425 | 1.00 |
| | one-shot, held-out story | 0.075 | 0.95 |
| | multi-turn | 0.52 | 0.71 |

## Serve it on Modal

```python
import subprocess
import modal

image = modal.Image.debian_slim(python_version="3.12").uv_pip_install("vllm==0.34.0").env({"HF_HOME": "/vol/hf"})
app = modal.App("pd-adapters-serve", image=image)
vol = modal.Volume.from_name("pd-pilot")

@app.function(gpu="H100", volumes={"/vol": vol}, timeout=3600)
@modal.concurrent(max_inputs=64)
@modal.web_server(8000, startup_timeout=600)
def serve():
    subprocess.Popen(
        "vllm serve Qwen/Qwen3.5-9B --port 8000 --max-model-len 8192 "
        "--enable-lora --max-lora-rank 16 "
        "--lora-modules qwen-pd-coop=/vol/adapters/short2/qwen3.5-9b_coop_oneshot/final "
        """--default-chat-template-kwargs '{"enable_thinking": false}'""",
        shell=True,
    )
```

`modal serve` (or `modal deploy`) prints the URL. It is an OpenAI-compatible endpoint at `<url>/v1`:

- `model="Qwen/Qwen3.5-9B"`: base model
- `model="qwen-pd-coop"`: post-RL model

For OLMo, swap in its base checkpoint and adapter path from the table. One server serves one base model.

Point Sotopia at `<url>/v1` with the model name, in the custom OpenAI-compatible model format your Sotopia setup already uses.

## Things to get right

- **Thinking off for Qwen3.5.** Training used `enable_thinking: false`. If your vLLM version rejects `--default-chat-template-kwargs`, send `"chat_template_kwargs": {"enable_thinking": false}` in each request's extra body instead.
- **Same settings for base and trained.** Use the same server, sampling settings and Sotopia scenarios for both models, so the adapter is the only difference.
- **One GPU in the workspace.** While this server runs, training jobs wait, and the reverse is also true. Stop the server when you are done.
- **Check that the adapter loaded.** Verified for Qwen: loading the adapter through vLLM's LoRA path (base + adapter, as in the snippet) reproduces the trained behaviour: coop 1.00 / 0.95 / 1.00 (one-shot training stories / held-out / multi-turn), vs 1.00 / 0.90 / 1.00 from the trainer and 0.675 / 0.40 / 0.59 for the base model (`pilot/logs/train/short2/qwen3.5-9b_coop_oneshot/lora_check.json`). OLMo's adapter has not been checked this way yet. If a server's adapter seems to do nothing, the layer names may not match, and it can load silently and behave like the base model. Quick check: ask both models the same PD prompt several times. The trained model should almost always pick the cooperative label. Or run `modal run pilot/train_grpo.py --config pilot/runs/short2.json --check <run_id>`: it loads the adapter the same way and should reproduce the "after" numbers.
- **Expect subtle effects.** Training only taught the model which label to write after `ACTION:` in a PD prompt. Any change in free-form Sotopia dialogue is what we're testing, so it may be small.

## Snippet status

The snippet above has not been run yet. The vLLM flags are written for vLLM 0.34 (the version training used). Check `vllm serve --help` if a flag is rejected.
