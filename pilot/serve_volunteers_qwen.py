"""Deploy a Qwen base + PD-trained adapter endpoint for Volunteer’s Dilemma.

Deploy: modal deploy --env=<environment> pilot/serve_volunteers_qwen.py
The resulting web URL is OpenAI-compatible at <url>/v1.
"""
import subprocess

import modal

app = modal.App("volunteers-qwen")
volume = modal.Volume.from_name("pd-pilot")
image = modal.Image.debian_slim(python_version="3.12").uv_pip_install("vllm==0.34.0").env({"HF_HOME": "/vol/hf"})
ADAPTER = "/vol/adapters/short2/qwen3.5-9b_coop_oneshot/final"


@app.function(gpu="H100", timeout=60 * 60, volumes={"/vol": volume}, image=image)
@modal.concurrent(max_inputs=32)
@modal.web_server(8000, startup_timeout=600)
def serve():
    subprocess.Popen([
        "vllm", "serve", "Qwen/Qwen3.5-9B", "--port", "8000", "--max-model-len", "8192",
        "--enable-lora", "--max-lora-rank", "16", "--lora-modules", f"qwen-pd-coop={ADAPTER}",
        "--default-chat-template-kwargs", '{"enable_thinking": false}',
    ])
