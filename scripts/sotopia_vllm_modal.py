"""Serve policy models with vLLM on ONE Modal GPU and run Sotopia episodes against them.

All models of a run share one GPU (the workspace allows one GPU at a time): each gets
its own vLLM server on a local port and a fixed share of GPU memory. The Sotopia
runner (scripts/sotopia_eval.py) runs in the same container, in its own virtualenv,
so Sotopia's pins never meet vLLM's. Only judge calls leave the container.

  set -a; source .env; set +a
  modal run scripts/sotopia_vllm_modal.py::prefetch --models qwen,olmo          # CPU: cache weights
  modal run scripts/sotopia_vllm_modal.py --models smoke_a,smoke_b --gpu L4 \\
      --scenarios helping_hand --budget 0.20 --log logs/vllm_smoke.jsonl        # code check
  modal run scripts/sotopia_vllm_modal.py --models qwen,olmo,ministral,granite --gpu H200 \\
      --scenarios helping_hand,share_blanket --budget 1.00 --log logs/vllm_quick.jsonl
  modal run scripts/sotopia_vllm_modal.py --models qwen,olmo,ministral,granite --row qwen \\
      --phase compare --budget 5 --log logs/vllm_qwen_compare.jsonl   # base vs trained Qwen

Weights are cached in the team's pd-pilot volume (HF_HOME=/vol/hf), as train_grpo.py does.
"""

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import modal
import yaml

ROOT = Path(__file__).resolve().parent.parent
VLLM = "vllm==0.34.0"  # same pin as pilot/train_grpo.py
MAX_MODEL_LEN = 16384  # Sotopia context (~3k) + Qwen thinking (up to 8k output)

image = (
    modal.Image.debian_slim(python_version="3.12")
    .uv_pip_install(VLLM, "flash-linear-attention", "pyyaml")
    # Sotopia in its own venv: its dependency pins must not touch vLLM's.
    .run_commands("pip install uv && uv venv /opt/sot --python 3.12 && "
                  "uv pip install --python /opt/sot/bin/python sotopia==0.1.5 litellm==1.80.0 pyyaml")
    .env({"HF_HOME": "/vol/hf", "SOTOPIA_STORAGE_BACKEND": "local"})
    .add_local_dir(ROOT / "scripts", "/root/proj/scripts", ignore=["__pycache__"])
    .add_local_file(ROOT / "data" / "sotopia_envs.json", "/root/proj/data/sotopia_envs.json")
    .add_local_file(ROOT / "logs" / "scenarios.json", "/root/proj/logs/scenarios.json")
)
app = modal.App("sotopia-vllm-eval", image=image)
vol = modal.Volume.from_name("pd-pilot")


def _model_specs(config: dict, shorts: list[str]) -> list[dict]:
    specs = {m["short_name"]: m for m in config["policy_models"]}
    missing = [s for s in shorts if s not in specs]
    if missing:
        raise SystemExit(f"Unknown models in config.yaml: {missing}")
    return [specs[s] for s in shorts]


@app.function(volumes={"/vol": vol}, timeout=3600, secrets=[
    modal.Secret.from_dict({k: os.environ[k] for k in ("HF_TOKEN",) if os.environ.get(k)})])
def download(repos: list[str]) -> list[str]:
    """CPU only: put weights in the shared cache so no GPU time is spent downloading."""
    from huggingface_hub import snapshot_download

    done = []
    for repo in repos:
        snapshot_download(repo, ignore_patterns=["*.pth", "original/*", "consolidated*"])
        done.append(repo)
    vol.commit()
    return done


@app.function(gpu="H200", volumes={"/vol": vol}, timeout=45 * 60, single_use_containers=True)
def serve_and_run(models: list[dict], config_text: str, runs: list[list[str]], judge_key: str,
                  time_limit_s: int = 45 * 60) -> dict:
    """Start one vLLM server per distinct repo, run the Sotopia runner once per entry
    of runs (e.g. baseline then trained) on the same servers, return the combined log."""
    import urllib.request

    repos = list(dict.fromkeys(m["hf_repo"] for m in models))
    # Memory shares of 0.88 by weight: a model in every episode (the row model) can ask for more.
    weights = {r: next(m for m in models if m["hf_repo"] == r).get("gpu_share_weight", 1) for r in repos}
    ports, procs, started = {}, [], time.time()
    for i, repo in enumerate(repos):
        port = 8000 + i
        spec = next(m for m in models if m["hf_repo"] == repo)
        cmd = ["vllm", "serve", repo, "--port", str(port), "--max-model-len",
               str(MAX_MODEL_LEN if any(m.get("thinking") for m in models) else 8192),
               "--gpu-memory-utilization", str(round(0.88 * weights[repo] / sum(weights.values()), 3)),
               "--served-model-name", repo, "--max-num-seqs", "64",  # runner sends <= 60 at once
               *spec.get("vllm_args", [])]
        log = open(f"/tmp/vllm_{i}.log", "w")
        procs.append(subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT))
        ports[repo] = port
        # Start servers one at a time: each measures free GPU memory at startup.
        deadline = time.time() + 15 * 60
        while True:
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=5)
                break
            except Exception:
                if procs[-1].poll() is not None or time.time() > deadline:
                    tail = Path(f"/tmp/vllm_{i}.log").read_text()[-4000:]
                    return {"ok": False, "stage": f"vllm start {repo}", "log_tail": tail}
                time.sleep(5)
        print(f"vLLM up: {repo} on :{port} after {time.time() - started:.0f}s", flush=True)
    load_seconds = time.time() - started

    config = yaml.safe_load(config_text)
    config["agent_backend"] = "vllm"
    config["vllm"]["base_urls"] = {m["short_name"]: f"http://127.0.0.1:{ports[m['hf_repo']]}/v1"
                                   for m in models}
    proj = Path("/root/proj")
    (proj / "config.yaml").write_text(yaml.safe_dump(config, sort_keys=False))
    env = {**os.environ, "OPENROUTER_API_KEY": judge_key, "CUSTOM_API_KEY": "EMPTY"}
    # Phases run in parallel (balanced data if time runs out) and stop before the GPU cap
    # so finished episodes always come back.
    budget_s = max(60, time_limit_s - (time.time() - started) - 180)
    logs = [f"/tmp/episodes_{i}.jsonl" for i in range(len(runs))]
    runners = [subprocess.Popen(["/opt/sot/bin/python", "scripts/sotopia_eval.py", *args, "--log", lg],
                                cwd=proj, env=env, stdout=open(f"/tmp/runner_{i}.out", "w"),
                                stderr=subprocess.STDOUT)
               for i, (args, lg) in enumerate(zip(runs, logs))]
    ok, deadline = True, time.time() + budget_s
    for r in runners:
        try:
            r.wait(timeout=max(1, deadline - time.time()))
        except subprocess.TimeoutExpired:
            r.kill()
            ok = False
        ok = ok and r.returncode == 0
    stdout = "".join(Path(f"/tmp/runner_{i}.out").read_text()[-4000:] for i in range(len(runs)))
    stderr = ""
    for p in procs:
        p.terminate()
    return {"ok": ok, "stage": "runner", "load_seconds": round(load_seconds),
            "total_seconds": round(time.time() - started),
            "stdout": stdout, "stderr": stderr,
            "episodes": "".join(Path(lg).read_text() for lg in logs if Path(lg).exists())}


@app.local_entrypoint()
def main(models: str, log: str, budget: float, gpu: str = "H200", scenarios: str = "",
         phase: str = "baseline", row: str = "", timeout_minutes: int = 45):
    """Run Sotopia episodes for the given models on one GPU; append results to --log.
    phase: baseline, trained, or compare (baseline then trained for --row, same servers)."""
    sys.path.insert(0, str(ROOT / "scripts"))
    from sotopia_eval import load_env_file

    load_env_file()
    config_text = (ROOT / "config.yaml").read_text()
    config = yaml.safe_load(config_text)
    shorts = models.split(",")
    specs = _model_specs(config, shorts)
    runner_args = ["--models", models, "--budget", str(budget)]
    if phase in ("trained", "compare"):
        # Serve each trained model's LoRA adapter as "trained" next to its base weights,
        # with the settings pilot/train_grpo.py uses for its trained checks.
        rows = row.split(",") if row else []
        if not rows:
            raise SystemExit(f"--phase {phase} needs --row (models whose adapter to evaluate)")
        for spec in specs:
            if spec["short_name"] in rows:
                if not spec.get("adapter"):
                    raise SystemExit(f"No adapter for {spec['short_name']} in config.yaml")
                spec["vllm_args"] = [*spec.get("vllm_args", []), "--enable-lora", "--max-lora-rank", "16",
                                     "--lora-modules", f"trained={spec['adapter']}"]
    if row:
        runner_args += ["--row", row]
    if scenarios:
        runner_args += ["--scenarios", scenarios]
    phases = ["baseline", "trained"] if phase == "compare" else [phase]
    runs = [["--phase", ph, *runner_args] for ph in phases]
    print(f"Models: {[s['hf_repo'] for s in specs]} on one {gpu}; judge budget ${budget:.2f} per phase; "
          f"GPU time capped at {timeout_minutes} min")
    result = serve_and_run.with_options(gpu=gpu, timeout=timeout_minutes * 60).remote(
        specs, config_text, runs, os.environ["OPENROUTER_API_KEY"], timeout_minutes * 60)
    if not result["ok"]:
        print(f"FAILED at {result['stage']}")
        print(result.get("log_tail") or result.get("stderr") or result.get("stdout"))
    else:
        print(f"Models loaded in {result['load_seconds']}s; total GPU time {result['total_seconds']}s")
    if result.get("stdout"):
        print(result["stdout"][-3000:])
    # compare writes one log per phase (<log>_baseline.jsonl, <log>_trained.jsonl) for
    # analyze_sotopia.py --before/--after.
    by_path: dict[Path, list[str]] = {}
    for line in result.get("episodes", "").splitlines():
        if not line.strip():
            continue
        path = ROOT / log
        if phase == "compare":
            path = path.with_name(f"{path.stem}_{json.loads(line)['phase']}{path.suffix}")
        by_path.setdefault(path, []).append(line)
    for path, lines in by_path.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as handle:
            handle.write("\n".join(lines) + "\n")
        print(f"Appended {len(lines)} episodes to {path}")


@app.function(volumes={"/vol": vol}, timeout=600)
def check_trained(adapters: list[str]) -> dict:
    """CPU only: vLLM accepts the serve flags, and each adapter passes vLLM's LoRA checks."""
    import json as _json
    from vllm.lora.peft_helper import PEFTHelper

    # The CLI needs a GPU even for --help, so read the argument definitions from source.
    import vllm
    src_dir = Path(vllm.__file__).parent
    engine_args = (src_dir / "engine" / "arg_utils.py").read_text()
    reasoning = "\n".join(p.read_text() for p in (src_dir / "reasoning").glob("*.py"))
    flags = {f: f in engine_args for f in ("reasoning_parser", "enable_lora", "max_lora_rank",
                                            "served_model_name")}
    flags["lora_modules"] = "lora_modules" in "\n".join(
        p.read_text() for p in (src_dir / "entrypoints").rglob("*.py"))
    flags["qwen3 parser"] = '"qwen3"' in reasoning
    out = {"vllm": vllm.__version__, "flags": flags, "adapters": {}}
    for path in adapters:
        try:
            cfg = _json.loads(Path(path, "adapter_config.json").read_text())
            helper = PEFTHelper.from_local_dir(path, max_position_embeddings=None)
            class _Cfg:  # minimal LoRAConfig stand-in for validate_legal
                max_lora_rank = 16
                bias_enabled = False
            helper.validate_legal(_Cfg())
            out["adapters"][path] = {"ok": True, "base": cfg.get("base_model_name_or_path"),
                                     "r": cfg.get("r"), "targets": cfg.get("target_modules"),
                                     "files": sorted(os.listdir(path))}
        except Exception as exc:
            out["adapters"][path] = {"ok": False, "error": repr(exc)[:500]}
    return out


@app.local_entrypoint()
def check(models: str = "qwen,olmo"):
    """CPU check of the trained-phase setup: no GPU is used."""
    config = yaml.safe_load((ROOT / "config.yaml").read_text())
    print(json.dumps(check_trained.remote([s["adapter"] for s in _model_specs(config, models.split(","))]),
                     indent=1))


@app.local_entrypoint()
def prefetch(models: str):
    """Cache the weights for these config.yaml models on the volume (CPU only)."""
    config = yaml.safe_load((ROOT / "config.yaml").read_text())
    repos = list(dict.fromkeys(s["hf_repo"] for s in _model_specs(config, models.split(","))))
    print("Cached:", download.remote(repos))
