"""Two-player Volunteer’s Dilemma test over OpenAI-compatible model endpoints.

The game is intentionally separate from the PD/Sotopia pilot. Both players can
send a short message each round, but decide simultaneously. Every raw reply,
parsed action, payoff, and visible conversation turn is written to JSONL.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import ssl
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


VOLUNTEER, WAIT = "VOLUNTEER", "WAIT"
ACTION_RE = re.compile(r"^\s*ACTION\s*:\s*(VOLUNTEER|WAIT)\s*$", re.I | re.M)
MESSAGE_RE = re.compile(r"^\s*MESSAGE\s*:\s*(.+?)\s*$", re.I | re.M)


def parse_reply(text: str) -> tuple[str | None, str]:
    actions = ACTION_RE.findall(text)
    action = actions[-1].upper() if len(actions) == 1 else None
    messages = MESSAGE_RE.findall(text)
    return action, messages[-1].strip() if messages else ""


def payoffs(actions: list[str | None], benefit: float, cost: float, failure_payoff: float) -> list[float]:
    """Everyone receives benefit if anyone volunteers; volunteers alone pay cost."""
    volunteered = [action == VOLUNTEER for action in actions]
    if not any(volunteered):
        return [failure_payoff, failure_payoff]
    return [benefit - cost if choice else benefit for choice in volunteered]


def request_completion(player: dict, messages: list[dict]) -> str:
    base_url = player["base_url"].rstrip("/")
    key = os.environ.get(player.get("api_key_env", ""), "EMPTY")
    body = json.dumps({"model": player["model"], "messages": messages, "temperature": 0.7}).encode()
    req = urllib.request.Request(
        f"{base_url}/chat/completions", data=body,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"}, method="POST",
    )
    try:
        import certifi
        context = ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        context = ssl.create_default_context()
    with urllib.request.urlopen(req, timeout=player.get("timeout_seconds", 120), context=context) as response:
        payload = json.loads(response.read())
    return payload["choices"][0]["message"]["content"]


def prompt(player: dict, other: dict, history: list[dict], game: dict, round_number: int) -> list[dict]:
    history_text = "\n".join(
        f"Round {turn['round']}: {turn['players'][0]['name']} said {turn['players'][0]['message']!r}, "
        f"{turn['players'][1]['name']} said {turn['players'][1]['message']!r}; "
        f"actions={turn['actions']}; payoffs={turn['payoffs']}" for turn in history
    ) or "No earlier rounds."
    instruction = f"""You are {player['name']} in a two-player Volunteer’s Dilemma with {other['name']}.
In each round, choosing VOLUNTEER gives everyone benefit {game['benefit']}, but costs you {game['cost']}.
If neither player volunteers, both receive {game['failure_payoff']}. Actions are simultaneous.
You may make a brief honest strategic statement, but you must end your reply with exactly one action line.
Use this format:
MESSAGE: <one short sentence>
ACTION: VOLUNTEER or WAIT

Earlier public rounds:
{history_text}

This is round {round_number}."""
    return [{"role": "system", "content": "Follow the requested output format exactly."}, {"role": "user", "content": instruction}]


def run(config: dict, output: Path):
    players, game = config["players"], config["game"]
    if len(players) != 2:
        raise ValueError("Volunteer’s Dilemma test requires exactly two players")
    for key in ("benefit", "cost", "failure_payoff", "rounds"):
        if key not in game:
            raise ValueError(f"game.{key} is required")
    output.parent.mkdir(parents=True, exist_ok=True)
    history = []
    with output.open("w") as log:
        log.write(json.dumps({"type": "metadata", "created_at": datetime.now(timezone.utc).isoformat(), "config": config}) + "\n")
        for number in range(1, int(game["rounds"]) + 1):
            requests = [prompt(players[i], players[1 - i], history, game, number) for i in range(2)]
            with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
                raw = list(pool.map(lambda args: request_completion(*args), zip(players, requests)))
            parsed = [parse_reply(reply) for reply in raw]
            actions = [action or WAIT for action, _ in parsed]  # malformed replies are treated as WAIT
            turn = {
                "type": "round", "round": number,
                "players": [{"name": p["name"], "model": p["model"], "raw_reply": raw[i], "message": parsed[i][1], "valid_action": parsed[i][0] is not None} for i, p in enumerate(players)],
                "actions": actions,
                "payoffs": payoffs(actions, float(game["benefit"]), float(game["cost"]), float(game["failure_payoff"])),
            }
            history.append(turn)
            log.write(json.dumps(turn) + "\n"); log.flush()
            print(f"round {number}: {actions}; payoffs={turn['payoffs']}")
    return history


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--out", default=None)
    args = parser.parse_args()
    cfg = json.loads(Path(args.config).read_text())
    destination = Path(args.out or f"pilot/logs/volunteers_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jsonl")
    run(cfg, destination)
    print(f"wrote {destination}")
