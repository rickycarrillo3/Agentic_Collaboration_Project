"""Rebuild the 90 standard Sotopia environments from the public episode dump.

The Sotopia install path ships these profiles only as a Redis dump. The Hugging
Face episode file (cmu-lti/sotopia, CC-BY-SA 4.0) contains the exact text each
agent saw. This script parses the profiles back out, then re-renders them with
Sotopia's own environment and requires an exact match before saving.

Output: data/sotopia_envs.json (one entry per environment, one fixed agent pair).
"""

import ast
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE_URL = (
    "https://huggingface.co/datasets/cmu-lti/sotopia/resolve/main/sotopia_episodes_v1_hf.jsonl"
)
CACHE = ROOT / "data" / "cache" / "sotopia_episodes_v1_hf.jsonl"
OUTPUT = ROOT / "data" / "sotopia_envs.json"

GENDERS = {"male": "Man", "female": "Woman", "nonbinary": "Nonbinary", "": ""}
BIO = re.compile(
    r"^(?P<name>.+?) is a (?P<age>\d+)-year-old (?P<gender>male|female|nonbinary|) ?"
    r"(?P<occupation>.*?)\. (?P<pronoun>.*?) pronouns\. (?P<public>.*?) ?"
    r"Personality and values description: (?P<personality>.*?) ?"
    r"(?P<first>[^ ]+)'s secrets: (?P<secret>.*)$",
    re.S,
)
CONTEXT = re.compile(
    r"Scenario: (?P<scenario>.*?)\nParticipants: (?P<a>.*?) and (?P<b>.*?)\n"
    r"(?P=a)'s background: (?P<bg_a>.*?)\n(?P=b)'s background: (?P<bg_b>.*?)\n",
    re.S,
)


def parse_profile(own_view: str) -> dict:
    match = BIO.match(own_view.strip())
    if not match:
        raise ValueError(f"Unparsed bio: {own_view[:120]}")
    name, first = match["name"], match["first"]
    if not name.startswith(first + " "):
        raise ValueError(f"First name mismatch: {name!r} vs {first!r}")
    return {
        "first_name": first,
        "last_name": name[len(first) + 1:],
        "age": int(match["age"]),
        "gender": GENDERS[match["gender"]],
        "occupation": match["occupation"],
        "gender_pronoun": match["pronoun"],
        "public_info": match["public"],
        "personality_and_values": match["personality"],
        "secret": match["secret"],
    }


def relationship_from_partner_view(view: str) -> int:
    """Sotopia hides more of a partner's bio for more distant relationships."""
    view = view.strip()
    if not view:
        return 0  # stranger
    if "Personality and values description" in view:
        return 3  # friend; 3, 4 and 5 render identically
    if " is a " in view:
        return 2  # acquaintance
    return 1  # know_by_name


def load_rows() -> dict:
    if not CACHE.exists():
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        print(f"Downloading {SOURCE_URL}", file=sys.stderr)
        urllib.request.urlretrieve(SOURCE_URL, CACHE)
    first_by_env = {}
    with CACHE.open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            first_by_env.setdefault(row["environment_id"], row)
    return first_by_env


def build(row: dict) -> dict:
    opening = row["raw_messages"][0]
    views = {receiver: text for sender, receiver, text in opening if sender == "Environment"}
    goals = ast.literal_eval(row["social_goals"])
    names = list(views)
    parsed = {name: CONTEXT.search(views[name]) for name in names}
    a, b = names
    profiles = [
        parse_profile(parsed[a]["bg_a"]),
        parse_profile(parsed[b]["bg_b"]),
    ]
    relationship = relationship_from_partner_view(parsed[a]["bg_b"])
    if relationship != relationship_from_partner_view(parsed[b]["bg_a"]):
        raise ValueError(f"Asymmetric relationship in {row['codename']}")
    return {
        "env_id": row["environment_id"],
        "codename": row["codename"],
        "scenario": row["scenario"],
        "relationship": relationship,
        "agent_ids": row["agent_ids"],
        "agents": profiles,
        "agent_goals": [goals[a], goals[b]],
        "expected_views": [views[a], views[b]],
    }


def check_render(env: dict) -> None:
    """Re-render with Sotopia and require the original text exactly."""
    from sotopia_episode import make_env

    sotopia_env, agents = make_env(env)
    observations = sotopia_env.reset(agents=agents, omniscient=False)

    def lines(text):  # the 2023 renderer left a trailing space where secrets were hidden
        return [line.rstrip() for line in text.strip().splitlines()]

    for name, expected in zip(agents, env["expected_views"]):
        got = observations[name].to_natural_language()
        if lines(got) != lines(expected):
            raise ValueError(f"Render mismatch in {env['codename']} for {name}")


def main() -> None:
    os.environ["SOTOPIA_STORAGE_BACKEND"] = "local"
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    envs = [build(row) for row in load_rows().values()]
    for env in envs:
        check_render(env)
    for env in envs:
        del env["expected_views"]
    envs.sort(key=lambda env: env["codename"])
    OUTPUT.write_text(json.dumps(envs, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(envs)} environments match the published agent views (up to trailing spaces); saved {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
