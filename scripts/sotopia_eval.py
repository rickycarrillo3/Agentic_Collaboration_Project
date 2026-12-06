"""Run the Sotopia pairing matrix from config.yaml and append one JSON line per episode.

Every episode is independent (fresh environment and agents, no shared memory).
Episodes run concurrently. Finished episodes are skipped on rerun, so an
interrupted run resumes where it stopped. Logs are append-only.

  .venv/bin/python scripts/sotopia_eval.py --phase baseline --log logs/sotopia_baseline_S1.jsonl
  .venv/bin/python scripts/sotopia_eval.py --phase baseline --models qwen --limit 2   # smoke test
  .venv/bin/python scripts/sotopia_eval.py --phase trained --row qwen --log logs/sotopia_trained_qwen.jsonl
"""

import argparse
import asyncio
import itertools
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))


def load_env_file():
    path = ROOT / ".env"
    if path.exists():
        for line in path.read_text().splitlines():
            key, sep, value = line.partition("=")
            if sep and key.strip() and not key.startswith("#"):
                os.environ.setdefault(key.strip(), value.strip().strip("'\""))


def pairings(models: list[str], phase: str, row: str | None, self_play: bool = False,
             checkpoint: str = "trained", partners: list[str] | None = None):
    """(seat model, checkpoint) pairs.

    baseline: each model against every other model (10 unordered pairs for 5 models);
      with --row, only pairs that include a row model, plus row-vs-itself so the trained
      row has a matching "before" partner.
    trained: each row model's adapter (checkpoint, default "trained") against every
      model's base, its own base included.
    self_play adds each model with a copy of itself.
    partners (with --row): a fixed set of base opponents for the row models instead."""
    rows = row.split(",") if row else []
    if partners and rows:
        if phase == "baseline":
            return [((m, "base"), (p, "base")) for m in rows for p in partners]
        return [((m, checkpoint), (p, "base")) for m in rows for p in partners]
    if phase == "baseline":
        pairs = [((m, "base"), (m, "base")) for m in models if self_play or m in rows]
        pairs += [((a, "base"), (b, "base")) for a, b in itertools.combinations(models, 2)
                  if not rows or a in rows or b in rows]
    else:
        pairs = []
        for m in rows or models:
            if self_play:
                pairs.append(((m, checkpoint), (m, checkpoint)))
            pairs += [((m, checkpoint), (other, "base")) for other in models]
    return pairs


def adapter_path(spec: dict, checkpoint: str) -> str | None:
    """The LoRA adapter for a checkpoint: "trained" is spec["adapter"]; others are named
    in spec["adapters"] (e.g. coop_long)."""
    if checkpoint == "base":
        return None
    return spec.get("adapter") if checkpoint == "trained" else (spec.get("adapters") or {}).get(checkpoint)


def endpoint(config: dict, short_name: str, checkpoint: str) -> dict:
    spec = next(m for m in config["policy_models"] if m["short_name"] == short_name)
    settings = config["sotopia"]
    if config["agent_backend"] == "openrouter":
        if checkpoint != "base" or not spec.get("openrouter"):
            raise SystemExit(f"{short_name}/{checkpoint} needs the Modal vLLM backend.")
        return {
            "model": spec["openrouter"],
            "base_url": config["openrouter_base_url"],
            "api_key_env": "OPENROUTER_API_KEY",
            "extra_body": {**(spec.get("openrouter_extra_body") or {}),
                           "provider": {"require_parameters": True}},
            "temperature": settings["agent_temperature"],
            "max_tokens": spec.get("max_tokens", settings["agent_max_tokens"]),
            "capture_reasoning": bool(spec.get("thinking")),
        }
    vllm = config["vllm"]
    if short_name not in vllm["base_urls"]:
        raise SystemExit(f"No vLLM base_url for {short_name} in config.yaml.")
    return {
        # Each adapter is served under its checkpoint name (vLLM --lora-modules <name>=<path>).
        # vLLM serves each repo under its config short names too, so two config entries on one
        # server (qwen, qwen_think) get separate routes and settings.
        "model": short_name if checkpoint == "base" else checkpoint,
        "adapter": adapter_path(spec, checkpoint),
        "base_url": vllm["base_urls"][short_name],
        "api_key_env": vllm.get("api_key_env") if os.environ.get(vllm.get("api_key_env", "")) else None,
        "extra_body": spec.get("vllm_extra_body") or {},
        "temperature": settings["agent_temperature"],
        "max_tokens": spec.get("max_tokens", settings["agent_max_tokens"]),
        "capture_reasoning": bool(spec.get("thinking")),
    }


def estimate_episode_cost(settings: dict, config: dict) -> float:
    """Mean reported cost of past episodes in logs/, or the configured fallback."""
    costs = []
    for path in (ROOT / "logs").glob("*.jsonl"):
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                record = json.loads(line)
                # Only episodes scored the current way (both judges) predict current cost.
                if record.get("cost_usd") and record.get("judges") == config["judges"]:
                    costs.append(record["cost_usd"])
    recent = costs[-200:]
    return max(sum(recent) / len(recent), 0.001) if recent else settings["cost_per_episode_fallback"]


def _git_commit() -> str | None:
    import subprocess
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True,
                              text=True, timeout=5).stdout.strip() or None
    except Exception:
        return None


def episode_key(item: dict) -> tuple:
    return (item["scenario_id"], item["rep"],
            item["agent1"]["model"], item["agent1"]["checkpoint"],
            item["agent2"]["model"], item["agent2"]["checkpoint"])


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=["baseline", "trained"], required=True)
    parser.add_argument("--log", help="JSONL log (default per PLAN.md naming)")
    parser.add_argument("--models", help="comma-separated short names (default: all in config)")
    parser.add_argument("--row", help="comma-separated row models: trained phase evaluates their adapters; baseline keeps only their pairs")
    parser.add_argument("--checkpoint", default="trained",
                        help="trained phase: which adapter (trained, or a name under adapters: in config)")
    parser.add_argument("--partners", help="with --row: fixed base opponents (comma-separated)")
    parser.add_argument("--limit", type=int, help="only the first N scenarios (smoke tests)")
    parser.add_argument("--scenarios", help="comma-separated codenames to run (quick tests)")
    parser.add_argument("--config", default=str(ROOT / "config.yaml"))
    parser.add_argument("--budget", type=float, help="USD cap for this run (default: config budget_usd)")
    parser.add_argument("--dry-run", action="store_true", help="print the plan and cost estimate; call nothing")
    args = parser.parse_args()

    load_env_file()
    config = yaml.safe_load(Path(args.config).read_text())
    settings = config["sotopia"]
    configured_models = [spec["short_name"] for spec in config["policy_models"]]
    model_order = {model: index for index, model in enumerate(configured_models)}
    models = args.models.split(",") if args.models else configured_models
    partners = args.partners.split(",") if args.partners else None
    pairs = pairings(models, args.phase, args.row, settings.get('self_play', False), args.checkpoint, partners)
    scenarios = json.loads((ROOT / settings["scenarios"]).read_text())["scenarios"]
    if args.scenarios:
        wanted = args.scenarios.split(",")
        scenarios = [s for s in scenarios if s["codename"] in wanted]
        if len(scenarios) != len(wanted):
            raise SystemExit(f"Unknown scenario codenames in {wanted}")
    if args.limit:
        scenarios = scenarios[: args.limit]
    default_log = ("logs/sotopia_baseline.jsonl" if args.phase == "baseline"
                   else f"logs/sotopia_trained_{(args.row or 'all').replace(',', '_')}.jsonl")
    log_path = ROOT / (args.log or default_log)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    import sotopia_episode

    judge_name = sotopia_episode.register({**config["judge"], "keep_raw": True})
    names = {}
    for model, checkpoint in {seat for pair in pairs for seat in pair}:
        names[(model, checkpoint)] = (endpoint(config, model, checkpoint),)
        names[(model, checkpoint)] += (sotopia_episode.register(names[(model, checkpoint)][0]),)

    jobs = []
    for pair in pairs:
        # Start from the same model order across phases and CLI selections.
        seat_a, seat_b = sorted(pair, key=lambda seat: model_order[seat[0]])
        for scenario_index, scenario in enumerate(scenarios):
            for rep in range(settings["episodes_per_scenario"]):
                # Alternate which model plays the scenario's first character.
                swap = (scenario_index + rep) % 2 == 1 and seat_a != seat_b
                first, second = (seat_b, seat_a) if swap else (seat_a, seat_b)
                jobs.append({
                    "scenario": scenario, "rep": rep,
                    "agent1": {"model": first[0], "checkpoint": first[1]},
                    "agent2": {"model": second[0], "checkpoint": second[1]},
                })

    done = set()
    if log_path.exists():
        for line in log_path.read_text().splitlines():
            record = json.loads(line)
            if record.get("judge_complete"):
                done.add(episode_key(record))
    todo = [j for j in jobs if episode_key({**j, "scenario_id": j["scenario"]["env_id"]}) not in done]
    budget = args.budget if args.budget is not None else settings["budget_usd"]
    per_episode = estimate_episode_cost(settings, config)
    estimate = per_episode * len(todo)
    print(f"{len(jobs)} episodes in matrix, {len(jobs) - len(todo)} already logged, "
          f"{len(todo)} to run -> {log_path}")
    print(f"Estimated cost ${estimate:.2f} (${per_episode:.3f}/episode x {len(todo)}); budget ${budget:.2f}")
    if args.dry_run:
        return
    if estimate > budget:
        raise SystemExit("Estimate exceeds the budget. Narrow the run (--models, --limit) "
                         "or pass a larger --budget explicitly.")

    # Provenance: enough to trace every episode back to code, config, run and model.
    import hashlib
    from cooperation_judge import PROMPT_ID
    provenance = {
        "git_commit": os.environ.get("SOTOPIA_GIT_COMMIT") or _git_commit(),
        "config_sha256": hashlib.sha256(Path(args.config).read_bytes()).hexdigest()[:16],
        "run_tag": os.environ.get("SOTOPIA_RUN_TAG"),
        "vllm_version": os.environ.get("SOTOPIA_VLLM_VERSION"),
        "judge_prompt": PROMPT_ID,
        "argv": sys.argv[1:],
    }
    envs = {e["env_id"]: e for e in json.loads((ROOT / "data/sotopia_envs.json").read_text())}
    semaphore = asyncio.Semaphore(settings["concurrency"])
    write_lock = asyncio.Lock()
    totals = {"ok": 0, "failed": 0, "cost": 0.0, "in_flight": 0, "skipped": 0}
    started = time.time()

    async def run(job):
        async with semaphore:
            # Hard stop: never start an episode that could push spending past the budget.
            if totals["cost"] + (totals["in_flight"] + 1) * per_episode > budget:
                totals["skipped"] += 1
                return
            totals["in_flight"] += 1
            scenario = job["scenario"]
            seats = [names[(job[k]["model"], job[k]["checkpoint"])] for k in ("agent1", "agent2")]
            record = {
                "phase": args.phase,
                "scenario_id": scenario["env_id"],
                "codename": scenario["codename"],
                "label": scenario["label"],
                "rep": job["rep"],
                "agent1": {**job["agent1"], "endpoint": seats[0][0]["model"],
                           "adapter": seats[0][0].get("adapter")},
                "agent2": {**job["agent2"], "endpoint": seats[1][0]["model"],
                           "adapter": seats[1][0].get("adapter")},
                "agent_backend": config["agent_backend"],
                "seat_settings": [{k: seats[i][0].get(k) for k in ("model", "adapter", "temperature", "max_tokens",
                                                                   "extra_body", "capture_reasoning")}
                                  for i in range(2)],
                "provenance": provenance,
                "judge": config["judge"]["model"],
                "started_at": datetime.now(timezone.utc).isoformat(),
            }
            try:
                result = await sotopia_episode.run_episode(
                    envs[scenario["env_id"]], [seats[0][1], seats[1][1]],
                    judge_name, settings["max_turns"],
                    cooperation_judge="cooperation" in config["judges"],
                    sotopia_eval="sotopia_eval" in config["judges"])
                record.update(result)
            except Exception as error:  # keep the run going; log the failure
                record.update({"judge_complete": False, "error": f"{type(error).__name__}: {error}"[:500]})
            async with write_lock:
                with log_path.open("a", encoding="utf-8") as handle:
                    handle.write(json.dumps(record, ensure_ascii=False) + "\n")
                totals["in_flight"] -= 1
                key = "ok" if record.get("judge_complete") else "failed"
                totals[key] += 1
                totals["cost"] += record.get("cost_usd") or 0
                print(f"[{totals['ok'] + totals['failed']}/{len(todo)}] {key:6} "
                      f"{record['codename']:<28} {job['agent1']['model']}/{job['agent2']['model']} "
                      f"joint_coop={record.get('joint_cooperation')} spent=${totals['cost']:.3f} "
                      f"{time.time() - started:.0f}s", flush=True)

    await asyncio.gather(*(run(job) for job in todo))
    print(f"Done: {totals['ok']} scored, {totals['failed']} failed (rerun to retry), "
          f"{totals['skipped']} not started (budget), OpenRouter-reported cost ${totals['cost']:.3f}")


if __name__ == "__main__":
    asyncio.run(main())
