"""Re-judge logged episodes from their transcripts, without replaying the conversation.

Uses: retry judge failures without biasing toward conversations the judge accepts,
and check judge consistency (same transcript, judged again).

  .venv/bin/python scripts/rejudge.py logs/X.jsonl --judge sotopia_eval --failed --budget 0.30
  .venv/bin/python scripts/rejudge.py logs/X.jsonl --judge cooperation --sample 10 --budget 0.60
Writes <log stem>.rejudge.jsonl (append-only).
"""

import argparse
import asyncio
import json
import random
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from sotopia_eval import load_env_file  # noqa: E402


async def rejudge(record: dict, env: dict, judge_name: str, judge: str) -> dict:
    import cooperation_judge
    import sotopia_episode as se
    from sotopia.messages import AgentAction, SimpleMessage

    ledger: list = []
    se._USAGE.set(ledger)
    sotopia_env, agents = se.make_env(env, judge=judge_name, sotopia_eval=(judge == "sotopia_eval"))
    sotopia_env.reset(agents=agents, omniscient=False)
    names = list(agents)
    assert names == record["agent_names"], "agent names differ from the log"
    out = {"scenario_id": record["scenario_id"], "rep": record["rep"],
           "agent1": record["agent1"], "agent2": record["agent2"], "judge": judge}
    if judge == "sotopia_eval":
        # Rebuild the inbox the evaluator reads: a turn marker, the speaker's action,
        # and "did nothing" for the other agent, as ParallelSotopiaEnv.astep records them.
        for item in record["transcript"]:
            sotopia_env.recv_message("Environment", SimpleMessage(message=f"Turn #{item['turn']}"))
            for name in names:
                action = (AgentAction(action_type=item["type"], argument=item["text"])
                          if name == item["speaker"] else AgentAction(action_type="none", argument=""))
                sotopia_env.recv_message(name, action)
        evaluator = sotopia_env.capturing_evaluator
        raw = await evaluator.__acall__(turn_number=len(record["transcript"]), messages=sotopia_env.inbox)
        scores = {name: {} for name in names}
        for agent_key, ((dimension, score), reasoning) in raw:
            scores[names[int(agent_key.split("_")[1]) - 1]][dimension] = {"reasoning": reasoning, "score": score}
        ok = all(set(se.DIMENSIONS) <= set(d) for d in scores.values())
        out.update({"scores": scores, "judge_complete": ok, "judge_attempts": evaluator.attempts,
                    "joint_goal": sum(scores[n]["goal"]["score"] for n in names) if ok else None})
    else:
        model, url = judge_name.removeprefix("custom/").split("@", 1)
        background = sotopia_env.background.to_natural_language()
        results = await asyncio.gather(*[
            cooperation_judge.judge_agent(se.generate.acompletion, model, url, background,
                                          record["transcript"], target=n, partner=names[1 - i])
            for i, n in enumerate(names)], return_exceptions=True)
        coop = {n: r for n, r in zip(names, results) if not isinstance(r, Exception)}
        # A full episode record with the new judgment, so analyze_sotopia.py can read it.
        keep = ("phase", "codename", "label", "agent_names", "transcript", "termination",
                "agent_backend", "started_at", "seconds")
        values = [c["cooperation"] for c in coop.values()]
        out.update({k: record.get(k) for k in keep})
        out.update({"cooperation": coop, "cooperation_prompt": cooperation_judge.PROMPT_ID,
                    "judges": ["cooperation"], "judge_complete": len(coop) == 2,
                    "joint_cooperation": sum(values) if len(coop) == 2 and None not in values else None,
                    "rejudged_from": record.get("cooperation_prompt") or "coop-judge-v1",
                    "call_errors": [f"{type(r).__name__}: {r}"[:200] for r in results if isinstance(r, Exception)]})
    out["judge_calls"] = [{k: v for k, v in c.items() if k != "raw"} for c in ledger]
    out["cost_usd"] = round(sum(c.get("cost") or 0 for c in ledger), 6)
    return out


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("log")
    parser.add_argument("--judge", choices=["sotopia_eval", "cooperation"], required=True)
    parser.add_argument("--failed", action="store_true", help="only episodes without a complete score")
    parser.add_argument("--sample", type=int, help="random sample of N scored episodes (consistency check)")
    parser.add_argument("--budget", type=float, required=True, help="USD cap; stops before exceeding it")
    parser.add_argument("--per-episode", type=float, default=0.05, help="cost estimate used for the cap")
    parser.add_argument("--out", help="output JSONL (default <log>.rejudge.jsonl)")
    args = parser.parse_args()

    load_env_file()
    config = yaml.safe_load((ROOT / "config.yaml").read_text())
    import sotopia_episode as se
    judge_name = se.register({**config["judge"], "keep_raw": True})
    envs = {e["env_id"]: e for e in json.loads((ROOT / "data/sotopia_envs.json").read_text())}

    records = [json.loads(line) for line in Path(args.log).read_text().splitlines() if line.strip()]
    key = lambda r: (r["scenario_id"], r["rep"], r["agent1"]["model"], r["agent2"]["model"])  # noqa: E731
    latest = {key(r): r for r in records if r.get("transcript")}
    if args.failed:
        done = {key(r) for r in records if r.get("judge_complete")}
        chosen = [r for k, r in latest.items() if k not in done]
    else:
        chosen = [r for r in latest.values() if r.get("judge_complete")]
        chosen = random.Random(0).sample(chosen, min(args.sample or len(chosen), len(chosen)))
    affordable = int(args.budget // args.per_episode)
    if len(chosen) > affordable:
        print(f"Budget ${args.budget:.2f} covers {affordable} of {len(chosen)} episodes; running those.")
        chosen = chosen[:affordable]
    out_path = Path(args.out) if args.out else Path(args.log).with_suffix(".rejudge.jsonl")
    spent = 0.0
    for record in chosen:
        if spent + args.per_episode > args.budget:
            break
        result = await rejudge(record, envs[record["scenario_id"]], judge_name, args.judge)
        spent += result["cost_usd"]
        with out_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(result, ensure_ascii=False) + "\n")
        providers = [(c.get("provider"), c.get("finish_reason") or c.get("error", "")[:40])
                     for c in result["judge_calls"]]
        print(f"{record['codename']:<26} {record['agent1']['model']}/{record['agent2']['model']} "
              f"complete={result['judge_complete']} calls={providers} ${result['cost_usd']:.3f}")
    print(f"Spent ${spent:.3f} -> {out_path}")


if __name__ == "__main__":
    asyncio.run(main())
