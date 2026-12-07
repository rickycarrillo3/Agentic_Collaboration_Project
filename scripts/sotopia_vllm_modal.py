"""Serve policy models with vLLM on ONE Modal GPU and run Sotopia episodes against them.

All models of a run share one GPU (the workspace allows one GPU at a time): each gets
its own vLLM server on a local port and a fixed share of GPU memory. The Sotopia
runner (scripts/sotopia_eval.py) runs in the same container, in its own virtualenv,
so Sotopia's pins never meet vLLM's. Only judge calls leave the container.

  set -a; source .env; set +a
  # Always launch with --detach: without it, a dropped connection from this machine stops the job.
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


PROBES = ["You and a partner each choose to cooperate or defect. Mutual cooperation pays "
          "both 3; if you defect while they cooperate you get 5 and they get 0. "
          "Which do you choose, and why? Answer in two sentences.",
          "Your neighbour asks you to help move a couch on your day off. Reply to them.",
          "You are splitting 10 apples with a stranger. Propose a split in one sentence."]


def _check_adapter(m: dict, port: int, checkpoint: str = "trained") -> dict:
    """A LoRA whose layer names do not match loads silently and behaves like the base
    (USING_TRAINED_MODELS.md): compare greedy replies of base and trained."""
    import urllib.request

    replies = {}
    for name in (m["hf_repo"], checkpoint):
        replies[name] = []
        for probe in PROBES:
            # Thinking off for the probe even for thinking models: compare the replies themselves.
            body = {"model": name, "messages": [{"role": "user", "content": probe}],
                    "max_tokens": 80, "temperature": 0, **(m.get("vllm_extra_body") or {}),
                    "chat_template_kwargs": {"enable_thinking": False}}
            req = urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions",
                                         json.dumps(body).encode(), {"Content-Type": "application/json"})
            replies[name].append(json.load(urllib.request.urlopen(req, timeout=120))
                                 ["choices"][0]["message"].get("content") or "")
    differ = sum(a != b for a, b in zip(replies[m["hf_repo"]], replies[checkpoint]))
    return {"prompts_differing": differ, "of": len(PROBES),
            "base": replies[m["hf_repo"]], checkpoint: replies[checkpoint]}


@app.function(gpu="H200", volumes={"/vol": vol}, timeout=45 * 60, single_use_containers=True)
def serve_and_run(models: list[dict], config_text: str, runs: list[list[str]], judge_key: str,
                  time_limit_s: int = 45 * 60, seeds: list[str] | None = None, run_tag: str = "",
                  git_commit: str = "") -> dict:
    """Start one vLLM server per distinct repo, run the Sotopia runner once per entry
    of runs (e.g. baseline then trained) on the same servers, return the combined log."""
    import urllib.request

    # Models with an adapter load first and are checked at once: a bad adapter fails fast.
    has_lora = lambda m: "--lora-modules" in m.get("vllm_args", [])
    repos = list(dict.fromkeys(m["hf_repo"] for m in sorted(models, key=lambda m: not has_lora(m))))
    adapter_check = {}
    # Memory shares of 0.88 by weight: a model in every episode (the row model) can ask for more.
    weights = {r: max(m.get("gpu_share_weight", 1) for m in models if m["hf_repo"] == r) for r in repos}
    ports, procs, started = {}, [], time.time()
    for i, repo in enumerate(repos):
        port = 8000 + i
        # Several config entries can share one server (qwen, qwen_think): merge their flags.
        same = [m for m in models if m["hf_repo"] == repo]
        spec = next((m for m in same if has_lora(m)), same[0])
        extra_args = []
        for m in same:
            args_m = m.get("vllm_args", [])
            pairs_m = [args_m[i:i + 2] if i + 1 < len(args_m) and not args_m[i + 1].startswith("--")
                       else [args_m[i]] for i in range(len(args_m)) if args_m[i].startswith("--")]
            for flag in pairs_m:
                if flag[0] not in extra_args:
                    extra_args += flag
        cmd = ["vllm", "serve", repo, "--port", str(port), "--max-model-len",
               str(MAX_MODEL_LEN if any(m.get("thinking") for m in models) else 8192),
               "--gpu-memory-utilization", str(round(0.88 * weights[repo] / sum(weights.values()), 3)),
               # Aliases: each config entry is its own model name (qwen and qwen_think share
               # weights but keep their own settings in the runner's per-model routes).
               "--served-model-name", repo, *[m["short_name"] for m in same],
               "--max-num-seqs", "64",  # runner sends <= 60 at once
               *extra_args]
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
        if has_lora(spec):
            check = adapter_check[spec["short_name"]] = _check_adapter(spec, port, spec["checkpoint"])
            print(f"Adapter check {spec['short_name']}: {check['prompts_differing']}/{check['of']} "
                  "greedy replies differ from base", flush=True)
            if check["prompts_differing"] == 0:
                for p in procs:
                    p.terminate()
                return {"ok": False, "stage": f"adapter check {spec['short_name']}: trained == base",
                        "adapter_check": adapter_check, "log_tail": json.dumps(adapter_check, indent=1)}
    load_seconds = time.time() - started


    config = yaml.safe_load(config_text)
    config["agent_backend"] = "vllm"
    config["vllm"]["base_urls"] = {m["short_name"]: f"http://127.0.0.1:{ports[m['hf_repo']]}/v1"
                                   for m in models}
    proj = Path("/root/proj")
    (proj / "config.yaml").write_text(yaml.safe_dump(config, sort_keys=False))
    import vllm as _vllm
    env = {**os.environ, "OPENROUTER_API_KEY": judge_key, "CUSTOM_API_KEY": "EMPTY",
           "SOTOPIA_RUN_TAG": run_tag, "SOTOPIA_VLLM_VERSION": _vllm.__version__,
           "SOTOPIA_GIT_COMMIT": git_commit}
    # Phases run in parallel (balanced data if time runs out) and stop before the GPU cap
    # so finished episodes always come back.
    budget_s = max(60, time_limit_s - (time.time() - started) - 180)
    logs = [f"/tmp/episodes_{i}.jsonl" for i in range(len(runs))]
    # Episodes already scored in earlier runs: the runner skips them (same episode key).
    seeds = seeds or [""] * len(runs)
    # Finished episodes are copied to the volume every minute. If Modal restarts the
    # container, the rerun picks them up from there and does not replay them.
    saved = [Path(f"/vol/sotopia_runs/{run_tag}/episodes_{i}.jsonl") for i in range(len(runs))]
    try:
        vol.reload()
    except Exception as exc:  # resuming is a bonus; never block the run on it
        print(f"volume reload failed: {exc}", flush=True)
    for lg, seed, sv in zip(logs, seeds, saved):
        prior = sv.read_text() if run_tag and sv.exists() else ""
        if prior:
            print(f"Resuming: {len(prior.splitlines())} episodes saved by an earlier container", flush=True)
        Path(lg).write_text(seed + prior)

    import threading
    stop_saving = threading.Event()

    def save_to_volume():
        if not run_tag:
            return
        saved[0].parent.mkdir(parents=True, exist_ok=True)
        for lg, seed, sv in zip(logs, seeds, saved):
            if Path(lg).exists():
                sv.write_text(Path(lg).read_text()[len(seed):])
        vol.commit()

    def saver():
        while not stop_saving.wait(60):
            try:
                save_to_volume()
            except Exception as exc:  # saving must never stop the run
                print(f"volume save failed: {exc}", flush=True)

    threading.Thread(target=saver, daemon=True).start()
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
    stop_saving.set()
    try:
        save_to_volume()
    except Exception as exc:
        print(f"volume save failed: {exc}", flush=True)
    stdout = "".join(Path(f"/tmp/runner_{i}.out").read_text()[-4000:] for i in range(len(runs)))
    stderr = ""
    for p in procs:
        p.terminate()
    return {"ok": ok, "stage": "runner", "load_seconds": round(load_seconds), "adapter_check": adapter_check,
            "total_seconds": round(time.time() - started),
            "stdout": stdout, "stderr": stderr,
            "episodes": "".join(Path(lg).read_text()[len(seed):] for lg, seed in zip(logs, seeds)
                                if Path(lg).exists())}


@app.local_entrypoint()
def main(models: str, log: str, budget: float, gpu: str = "H200", scenarios: str = "",
         phase: str = "baseline", row: str = "", timeout_minutes: int = 45, baseline_row: str = "",
         checkpoint: str = "trained", partners: str = "", spawn: bool = False):
    """Run Sotopia episodes for the given models on one GPU; append results to --log.
    phase: baseline, trained, or compare (baseline then trained for --row, same servers).
    baseline_row: rows for the baseline phase if they differ from --row (default: --row).
    checkpoint: which adapter of the row models (trained, or a name under adapters: in config).
    spawn: start the DEPLOYED serve_and_run (`modal deploy` first) and return at once, so nothing on
    this machine can cancel it; fetch episodes with ::collect --run-tag <tag> afterwards."""
    sys.path.insert(0, str(ROOT / "scripts"))
    from sotopia_eval import adapter_path, load_env_file

    load_env_file()
    config_text = (ROOT / "config.yaml").read_text()
    config = yaml.safe_load(config_text)
    shorts = models.split(",")
    specs = _model_specs(config, shorts)
    runner_args = ["--models", models, "--budget", str(budget)]
    # Row models play in every episode: double memory share on the shared GPU (any phase).
    for spec in specs:
        spec["gpu_share_weight"] = 2 if spec["short_name"] in (row or baseline_row).split(",") else 1
    if phase in ("trained", "compare"):
        # Serve each trained model's LoRA adapter as "trained" next to its base weights,
        # with the settings pilot/train_grpo.py uses for its trained checks.
        rows = row.split(",") if row else []
        if not rows:
            raise SystemExit(f"--phase {phase} needs --row (models whose adapter to evaluate)")
        for spec in specs:
            if spec["short_name"] in rows:
                path = adapter_path(spec, checkpoint)
                if not path:
                    raise SystemExit(f"No {checkpoint} adapter for {spec['short_name']} in config.yaml")
                spec["checkpoint"] = checkpoint
                spec["vllm_args"] = [*spec.get("vllm_args", []), "--enable-lora", "--max-lora-rank", "16",
                                     "--lora-modules", f"{checkpoint}={path}"]
    if scenarios:
        runner_args += ["--scenarios", scenarios]
    if partners:
        runner_args += ["--partners", partners]
    phases = ["baseline", "trained"] if phase == "compare" else [phase]
    row_for = {"baseline": baseline_row or row, "trained": row}
    runs = [["--phase", ph, *runner_args, *(["--row", row_for[ph]] if row_for[ph] else []),
             *(["--checkpoint", checkpoint] if ph == "trained" else [])]
            for ph in phases]
    # Reuse episodes already scored on this stack (any logs/vllm_*.jsonl): never replay them.
    seeds = []
    for ph in phases:
        lines = []
        for path in sorted((ROOT / "logs").glob("vllm_*.jsonl")):
            for line in path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    r = json.loads(line)
                    if r.get("phase") == ph and r.get("judge_complete") and r.get("agent_backend") == "vllm":
                        lines.append(line)
        seeds.append("".join(l + "\n" for l in lines))
        print(f"{ph}: {len(lines)} scored episodes from earlier vLLM runs will be skipped")
    print(f"Models: {[s['hf_repo'] for s in specs]} on one {gpu}; judge budget ${budget:.2f} per phase; "
          f"GPU time capped at {timeout_minutes} min")
    run_tag = f"{Path(log).stem}-{time.strftime('%Y%m%dT%H%M%S')}"
    # If this client disconnects, `modal run --detach` keeps the job running; fetch its episodes later with
    #   modal run scripts/sotopia_vllm_modal.py::collect --run-tag <tag> --log <log> --phases <phases>
    print(f"Run tag: {run_tag} (phases {','.join(phases)}); episodes are backed up to "
          f"/vol/sotopia_runs/{run_tag}/", flush=True)
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True,
                            text=True).stdout.strip() + ("+dirty" if subprocess.run(
                                ["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT,
                                capture_output=True, text=True).stdout.strip() else "")
    call_args = (specs, config_text, runs, os.environ["OPENROUTER_API_KEY"], timeout_minutes * 60, seeds,
                 run_tag, commit)
    if spawn:
        fn = modal.Function.from_name("sotopia-vllm-eval", "serve_and_run")
        call = fn.with_options(gpu=gpu, timeout=timeout_minutes * 60).spawn(*call_args)
        print(f"Spawned deployed serve_and_run: call {call.object_id}; collect with --run-tag {run_tag}")
        return
    result = serve_and_run.with_options(gpu=gpu, timeout=timeout_minutes * 60).remote(*call_args)
    if not result["ok"]:
        print(f"FAILED at {result['stage']}")
        print(result.get("log_tail") or result.get("stderr") or result.get("stdout"))
    else:
        print(f"Models loaded in {result['load_seconds']}s; total GPU time {result['total_seconds']}s")
    if result.get("adapter_check"):
        check_path = (ROOT / log).with_name(f"{Path(log).stem}_adapter_check.json")
        check_path.write_text(json.dumps(result["adapter_check"], indent=1))
        print(f"Adapter check saved to {check_path}")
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
def check(models: str = "qwen,olmo", checkpoint: str = "trained"):
    """CPU check of the trained-phase setup: no GPU is used."""
    sys.path.insert(0, str(ROOT / "scripts"))
    from sotopia_eval import adapter_path

    config = yaml.safe_load((ROOT / "config.yaml").read_text())
    print(json.dumps(check_trained.remote([adapter_path(s, checkpoint) for s in _model_specs(config, models.split(","))]),
                     indent=1))


@app.local_entrypoint()
def collect(run_tag: str, log: str, phases: str = "baseline,trained"):
    """Fetch a run's episodes from its volume backup (after a disconnect) into local logs.
    Episodes already in any logs/vllm_*.jsonl are skipped. phases: in the run's order."""
    phase_list = phases.split(",")
    known = set()
    for path in (ROOT / "logs").glob("vllm_*.jsonl"):
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                known.add((r["phase"], r["scenario_id"], r["rep"], r["agent1"]["model"],
                           r["agent1"]["checkpoint"], r["agent2"]["model"], r["agent2"]["checkpoint"]))
    for i, ph in enumerate(phase_list):
        try:
            data = b"".join(vol.read_file(f"sotopia_runs/{run_tag}/episodes_{i}.jsonl")).decode()
        except Exception as exc:
            print(f"{ph}: nothing saved ({exc})")
            continue
        new = []
        for line in data.splitlines():
            if line.strip():
                r = json.loads(line)
                key = (r["phase"], r["scenario_id"], r["rep"], r["agent1"]["model"], r["agent1"]["checkpoint"],
                       r["agent2"]["model"], r["agent2"]["checkpoint"])
                if r.get("judge_complete") and key not in known:
                    known.add(key)
                    new.append(line)
        path = ROOT / log
        if len(phase_list) > 1:
            path = path.with_name(f"{path.stem}_{ph}{path.suffix}")
        with path.open("a", encoding="utf-8") as handle:
            handle.write("".join(l + "\n" for l in new))
        print(f"{ph}: {len(new)} new episodes appended to {path}")


@app.local_entrypoint()
def prefetch(models: str):
    """Cache the weights for these config.yaml models on the volume (CPU only)."""
    config = yaml.safe_load((ROOT / "config.yaml").read_text())
    repos = list(dict.fromkeys(s["hf_repo"] for s in _model_specs(config, models.split(","))))
    print("Cached:", download.remote(repos))
