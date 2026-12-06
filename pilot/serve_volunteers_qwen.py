"""Deploy a Qwen base + PD-trained adapter endpoint for Volunteer’s Dilemma.

Deploy: modal deploy --env=<environment> pilot/serve_volunteers_qwen.py
The resulting web URL is OpenAI-compatible at <url>/v1.
Also serves untrained opponent bases (one L40S each, to stay off the H100s used for training).
"""
import subprocess

import modal

app = modal.App("volunteers-qwen")
volume = modal.Volume.from_name("pd-pilot")
image = modal.Image.debian_slim(python_version="3.12").uv_pip_install("vllm==0.34.0").env({"HF_HOME": "/vol/hf"})
ADAPTER = "/vol/adapters/short2/qwen3.5-9b_coop_oneshot/final"


@app.function(gpu="H100", timeout=60 * 60, volumes={"/vol": volume}, image=image, scaledown_window=300)
@modal.concurrent(max_inputs=32)
@modal.web_server(8000, startup_timeout=600)
def serve():
    subprocess.Popen([
        "vllm", "serve", "Qwen/Qwen3.5-9B", "--port", "8000", "--max-model-len", "8192",
        "--enable-lora", "--max-lora-rank", "16", "--lora-modules", f"qwen-pd-coop={ADAPTER}",
        "--default-chat-template-kwargs", '{"enable_thinking": false}',
    ])


def _serve_base(hf_id, *extra):
    subprocess.Popen(["vllm", "serve", hf_id, "--port", "8000", "--max-model-len", "8192", *extra])


BASE = dict(gpu="L40S", timeout=60 * 60, volumes={"/vol": volume}, image=image, scaledown_window=300)


@app.function(**BASE)
@modal.concurrent(max_inputs=32)
@modal.web_server(8000, startup_timeout=900)
def olmo():
    _serve_base("allenai/Olmo-3-7B-Instruct", "--enable-lora", "--max-lora-rank", "16",
                "--lora-modules", "olmo-pd-coop=/vol/adapters/short2/olmo3-7b_coop_oneshot/final")


@app.function(**BASE)
@modal.concurrent(max_inputs=32)
@modal.web_server(8000, startup_timeout=900)
def ministral():
    _serve_base("mistralai/Ministral-3-8B-Instruct-2512-BF16", "--enable-lora", "--max-lora-rank", "16",
                "--lora-modules", "ministral-pd-coop=/vol/adapters/short2/ministral3-8b_coop_oneshot/final")


@app.function(**BASE)
@modal.concurrent(max_inputs=32)
@modal.web_server(8000, startup_timeout=900)
def granite():
    _serve_base("ibm-granite/granite-3.3-8b-instruct", "--enable-lora", "--max-lora-rank", "16",
                "--lora-modules", "granite-pd-coop=/vol/adapters/short2/granite3.3-8b_coop_oneshot/final")
