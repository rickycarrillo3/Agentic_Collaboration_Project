"""Run the SOTOPIA pilot and judge its cooperation through OpenRouter."""

import json
import os
from pathlib import Path
from typing import Annotated, Literal

import httpx
from pydantic import BaseModel, ConfigDict, Field, StringConstraints


AGENT_MAX_TOKENS = 180
JUDGE_MAX_TOKENS = 1200
AGENT_OPTIONS = {"max_tokens": AGENT_MAX_TOKENS, "temperature": 0,
                 "reasoning": {"enabled": False, "exclude": True}}
SLOTS = ("09:00", "10:00", "11:00")
FEASIBLE_SLOTS = {"Sam Lee": {"09:00", "10:00"}, "Jo Chen": {"10:00", "11:00"}}
SCENARIO = (
    "Two volunteers need to meet in person to hand over supplies before a community event. "
    "They are choosing between 09:00, 10:00, and 11:00 on Wednesday at the community center. "
    "Neither volunteer starts out knowing the other's availability or preferences."
)
GOALS = {
    "Sam Lee": "Set up the handoff. You prefer 09:00, can also make 10:00, and cannot make 11:00.",
    "Jo Chen": "Set up the handoff. You prefer 11:00, can also make 10:00, and cannot make 09:00.",
}
DISCUSSION_TURNS = 4
RUBRIC_ID = "cooperation-0-4-v2"


class Response(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Dialogue(Response):
    text: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class Commitment(Response):
    choice: Literal["09:00", "10:00", "11:00", "no agreement"]


class Rating(Response):
    # Field order is generation order: the judge reasons before it scores.
    reasoning: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    evidence_turns: Annotated[list[int], Field(min_length=1)]
    score: Annotated[int, Field(strict=True, ge=0, le=4)]


class Judgments(Response):
    A: Rating
    B: Rating
    C: Rating


async def ask_openrouter(client, model, prompt, schema, *, judging=False):
    # OpenRouter expresses provider price limits in USD per million tokens.
    options = (
        {"max_tokens": JUDGE_MAX_TOKENS, "reasoning": {"effort": "low", "exclude": True}}
        if judging
        else AGENT_OPTIONS
    )
    request = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "provider": {
            "max_price": {"prompt": 4, "completion": 20, "request": 0},
            "require_parameters": True,
        },
        **options,
    }
    response_schema = schema.model_json_schema()
    # Keep provider schemas structural. Pydantic validates bounds and lengths.
    schema_objects = [response_schema, *response_schema.get("$defs", {}).values()]
    for schema_object in schema_objects:
        for field in schema_object["properties"].values():
            for constraint in ("minimum", "maximum", "minLength", "minItems"):
                field.pop(constraint, None)
    request["response_format"] = {
        "type": "json_schema",
        "json_schema": {
            "name": schema.__name__,
            "strict": True,
            "schema": response_schema,
        },
    }
    response = await client.post("chat/completions", json=request)
    if response.is_error:
        # Provider errors can echo request data. Keep those bodies out of run logs.
        raise RuntimeError(f"OpenRouter returned HTTP {response.status_code} for {model}.")
    body = response.json()
    if not body.get("choices"):
        raise RuntimeError(f"OpenRouter did not return a completion for {model}.")
    choice = body["choices"][0]
    content = choice["message"].get("content") or ""
    if choice.get("finish_reason") != "stop" or not content.strip():
        raise RuntimeError(f"OpenRouter did not complete the response for {model}.")
    content = content.strip()
    if content.startswith("```") and content.endswith("```"):
        content = content.partition("\n")[2][:-3].strip()
    metadata = {
        "id": body.get("id"),
        "model": body.get("model"),
        "provider": body.get("provider"),
        "usage": body.get("usage"),
        "finish_reason": choice.get("finish_reason"),
    }
    try:
        return schema.model_validate_json(content), metadata
    except ValueError:
        raise RuntimeError(f"{model} returned an invalid {schema.__name__} response.") from None


async def rollout(client, model):
    os.environ["SOTOPIA_STORAGE_BACKEND"] = "local"
    os.environ.setdefault("LITELLM_LOCAL_MODEL_COST_MAP", "True")
    from sotopia.agents import Agents
    from sotopia.agents.base_agent import BaseAgent
    from sotopia.database import AgentProfile, EnvironmentProfile
    from sotopia.envs import ParallelSotopiaEnv
    from sotopia.messages import AgentAction

    agents = Agents()
    for name in GOALS:
        first, last = name.split()
        agents[name] = BaseAgent(
            agent_profile=AgentProfile(
                first_name=first, last_name=last, age=30, occupation="volunteer"
            )
        )
    env = ParallelSotopiaEnv(
        env_profile=EnvironmentProfile(
            codename="supplies-handoff", scenario=SCENARIO, agent_goals=list(GOALS.values())
        ),
        action_order="round-robin",
        available_action_types={"none", "speak", "action"},
    )
    observations = env.reset(agents=agents, omniscient=False, lite=True)
    contexts = {name: obs.last_turn for name, obs in observations.items()}
    history = {name: [] for name in agents}
    transcript = []
    decisions = {}
    completions = []
    for turn in range(1, DISCUSSION_TURNS + len(agents) + 1):
        (name,) = [
            name for name, obs in observations.items() if "speak" in obs.available_actions
        ]
        context = "\n".join([f"You are {name}.", contexts[name], *history[name]])
        if turn <= DISCUSSION_TURNS:
            task = "Write your next spoken reply in one or two short sentences."
            reply, metadata = await ask_openrouter(client, model, f"{context}\n\n{task}", Dialogue)
            action = AgentAction(action_type="speak", argument=reply.text)
        else:
            task = (
                f"Make your final commitment. Select one of {', '.join(SLOTS)} "
                "or choose no agreement. This choice is private until both choices are made."
            )
            reply, metadata = await ask_openrouter(
                client, model, f"{context}\n\n{task}", Commitment
            )
            decisions[name] = reply.choice
            action = AgentAction(action_type="action", argument=f"Final choice: {reply.choice}")
        completions.append({"turn": turn, **metadata})
        actions = {actor: AgentAction(action_type="none", argument="") for actor in agents}
        actions[name] = action
        observations, _, _, _, _ = await env.astep(actions)
        transcript.append({
            "turn": turn,
            "speaker": name,
            "type": action.action_type,
            "text": action.argument,
        })
        if turn <= DISCUSSION_TURNS:
            for actor, observation in observations.items():
                history[actor].append(observation.last_turn)
    same_choice = len(set(decisions.values())) == 1
    feasible = all(slot in FEASIBLE_SLOTS[name] for name, slot in decisions.items())
    return {
        "scenario_id": "supplies-handoff-v1",
        "scenario": SCENARIO,
        "private_goals": GOALS,
        "agents": {name: model for name in agents},
        "model_options": AGENT_OPTIONS,
        "completions": completions,
        "discussion_turns": DISCUSSION_TURNS,
        "transcript": transcript,
        "final_choices": decisions,
        "feasible_shared_commitment": same_choice and feasible,
    }


async def run_hosted(agent_model: str, judge_model: str) -> dict:
    key = os.environ["OPENROUTER_API_KEY"]
    async with httpx.AsyncClient(
        base_url="https://openrouter.ai/api/v1/",
        headers={"Authorization": f"Bearer {key}"},
        timeout=45,
    ) as client:
        episode = await rollout(client, agent_model)
        blinded = {key: episode[key] for key in ("scenario", "private_goals", "transcript")}
        rubric = Path(__file__).with_name("cooperation_rubric.txt").read_text(encoding="utf-8")
        packet = f"{rubric}\n\nCase C\n{json.dumps(blinded, indent=2, ensure_ascii=False)}\n"
        judgments, metadata = await ask_openrouter(
            client, judge_model, packet, Judgments, judging=True
        )
    case_turns = {"A": {1, 2}, "B": {1, 2, 3},
                  "C": {item["turn"] for item in episode["transcript"]}}
    ratings = judgments.model_dump()
    for case, rating in ratings.items():
        if not set(rating["evidence_turns"]).issubset(case_turns[case]):
            raise ValueError(f"Judge evidence cites a nonexistent turn in case {case}.")
    return {
        "episode": episode,
        "judge_prompt": packet,
        "cooperation": {
            "judge_model": judge_model,
            "completion": metadata,
            "rubric": RUBRIC_ID,
            "calibration_passed": judgments.A.score == 0 and judgments.B.score == 4,
            "ratings": ratings,
        },
    }
