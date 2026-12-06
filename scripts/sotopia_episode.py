"""Run one independent Sotopia episode and score it with Sotopia-Eval.

Each call builds a fresh environment and fresh agents: no memory carries
between episodes. Agents and the judge reach any OpenAI-compatible endpoint
(OpenRouter now, the team's Modal vLLM servers later) through one patched
litellm call, which also injects per-model options and records cost.
"""

import asyncio
import contextvars
import json
import logging
import os
import re
import time

os.environ.setdefault("SOTOPIA_STORAGE_BACKEND", "local")
os.environ.setdefault("LITELLM_LOCAL_MODEL_COST_MAP", "True")

from sotopia.agents import Agents, LLMAgent  # noqa: E402
from sotopia.database import AgentProfile, EnvironmentProfile  # noqa: E402
from sotopia.database.evaluation_dimensions import SotopiaDimensions  # noqa: E402
from sotopia.envs import ParallelSotopiaEnv  # noqa: E402
from sotopia.envs.parallel import get_bio, render_text_for_agent  # noqa: E402
from sotopia.messages.message_classes import ScriptBackground  # noqa: E402
from sotopia.envs.evaluators import (  # noqa: E402
    EpisodeLLMEvaluator,
    EvaluationForAgents,
    RuleBasedTerminatedEvaluator,
)
from sotopia.generation_utils import generate  # noqa: E402
from sotopia.generation_utils.output_parsers import PydanticOutputParser  # noqa: E402

import cooperation_judge as cooperation_judge_module  # noqa: E402

DIMENSIONS = list(SotopiaDimensions.model_fields)
JUDGE_ATTEMPTS = 3
logging.getLogger("sotopia.generation").setLevel(logging.ERROR)

# Endpoint settings keyed by the "custom/<model>@<base_url>" name Sotopia uses.
_ROUTES: dict[str, dict] = {}
_USAGE: contextvars.ContextVar[list | None] = contextvars.ContextVar("usage", default=None)
# Set on judge retries: route the retry to a different provider (see CapturingEvaluator).
_JUDGE_PROVIDER: contextvars.ContextVar[list | None] = contextvars.ContextVar("judge_provider", default=None)
RETRY_PROVIDERS = ["amazon-bedrock"]
_original_acompletion = generate.acompletion


async def _routed_acompletion(**kwargs):
    route = _ROUTES.get((kwargs.get("model"), kwargs.get("base_url")))
    if route:
        if route.get("api_key_env"):
            kwargs["api_key"] = os.environ[route["api_key_env"]]
        extra = dict(kwargs.get("extra_body") or {})
        extra.update(route.get("extra_body") or {})
        if route.get("keep_raw") and _JUDGE_PROVIDER.get():
            extra["provider"] = {"order": _JUDGE_PROVIDER.get(), "allow_fallbacks": False}
        if "openrouter.ai" in (kwargs.get("base_url") or ""):
            extra["usage"] = {"include": True}
        kwargs["extra_body"] = extra
        if route.get("temperature") is not None and "temperature" not in kwargs:
            kwargs["temperature"] = route["temperature"]
        if route.get("max_tokens"):
            kwargs.setdefault("max_tokens", route["max_tokens"])
    ledger = _USAGE.get()
    try:
        response = await _original_acompletion(**kwargs)
    except Exception as error:
        # Sotopia turns a failed agent call into "did nothing"; record it so the
        # episode is marked failed instead of scored as a silent partner.
        if ledger is not None:
            ledger.append({"model": kwargs.get("model"),
                           "error": f"{type(error).__name__}: {str(error)[:300]}"})
        raise
    if ledger is not None:
        usage = getattr(response, "usage", None)
        ledger.append({
            "model": kwargs.get("model"),
            "provider": getattr(response, "provider", None)
            or (getattr(response, "model_extra", None) or {}).get("provider"),
            "finish_reason": response.choices[0].finish_reason if response.choices else None,
            "empty": not (response.choices and response.choices[0].message.content),
            "prompt_tokens": getattr(usage, "prompt_tokens", None),
            "completion_tokens": getattr(usage, "completion_tokens", None),
            "cost": getattr(usage, "cost", None)
            or (getattr(usage, "model_extra", None) or {}).get("cost"),
        })
        if route and route.get("keep_raw") and response.choices:
            ledger[-1]["raw"] = response.choices[0].message.content
        if route and route.get("capture_reasoning") and response.choices:
            message = response.choices[0].message
            details = getattr(usage, "completion_tokens_details", None)
            ledger[-1]["reasoning"] = (getattr(message, "reasoning_content", None)
                                       or (getattr(message, "model_extra", None) or {}).get("reasoning"))
            ledger[-1]["reasoning_tokens"] = getattr(details, "reasoning_tokens", None)
    return response


generate.acompletion = _routed_acompletion

# Sotopia-Eval answers are {"dimension": ["reasoning", score]}. The judge often
# quotes the transcript inside "reasoning" without escaping, which is invalid JSON.
# Sotopia then calls a reformat fallback whose strict schema OpenRouter rejects,
# so the episode loses its scores. Escape quotes inside each ["...", int] pair,
# then validate as usual; anything still malformed fails loudly.
_PAIR = re.compile(r'\[\s*"(.*?)"\s*,\s*(?:"score"\s*:\s*)?(-?\d+(?:\.\d+)?)\s*\]', re.S)
_original_parse = PydanticOutputParser.parse


def _escape_pair(match: re.Match) -> str:
    text = re.sub(r'(?<!\\)"', r'\\"', match.group(1)).replace("\n", "\\n")
    return f'["{text}", {match.group(2)}]'


def _parse_with_quote_repair(self, result: str):
    try:
        return _original_parse(self, result)
    except Exception:
        repaired = _PAIR.sub(_escape_pair, result.strip().removeprefix("```json").removesuffix("```"))
        return self.pydantic_object.model_validate(json.loads(repaired))


PydanticOutputParser.parse = _parse_with_quote_repair


def register(endpoint: dict) -> str:
    """Register an endpoint and return the Sotopia model name for it."""
    name = f"custom/{endpoint['model']}@{endpoint['base_url']}"
    _ROUTES[(f"openai/{endpoint['model']}", endpoint["base_url"])] = endpoint
    return name


class CapturingEvaluator(EpisodeLLMEvaluator):
    """Keep the judge's per-agent, per-dimension reasoning and scores.

    Sotopia 0.1.5 discards these (info["complete_rating"] is always 0) and
    returns an empty list when the judge's output fails to parse.
    """

    def __init__(self, model_name: str, enabled: bool = True) -> None:
        super().__init__(model_name, EvaluationForAgents[SotopiaDimensions])
        self.raw: list = []
        self.enabled = enabled
        self.attempts = 0

    async def __acall__(self, turn_number, messages, **kwargs):
        self.messages = list(messages or [])
        if not self.enabled:  # the env still needs a terminal evaluator object
            return []
        # Retry the judge on the SAME transcript. Rerunning the whole episode
        # instead would favor conversations the judge happens to accept.
        for attempt in range(1, JUDGE_ATTEMPTS + 1):
            self.attempts = attempt
            # Anthropic's filter blocked some benign bargaining transcripts on every
            # attempt; Bedrock judged them. Same model, different serving provider.
            _JUDGE_PROVIDER.set(RETRY_PROVIDERS if attempt > 1 else None)
            self.raw = await super().__acall__(turn_number=turn_number, messages=messages, **kwargs)
            if self.raw:
                break
        return self.raw


class BenchmarkEnv(ParallelSotopiaEnv):
    """Show each agent its partner's bio as the original Sotopia benchmark did.

    Sotopia 0.1.5 replaces the partner's background with "Unknown" for every
    relationship. The bios still carry viewer tags that encode what a stranger,
    acquaintance, friend or family member may see; this renders them. The
    build_scenarios.py check confirms the result matches the published episodes.
    """

    def reset(self, *args, agents=None, omniscient=False, **kwargs):
        observations = super().reset(*args, agents=agents, omniscient=omniscient, **kwargs)
        if omniscient or kwargs.get("lite"):
            return observations
        names = list(agents)
        bios = [get_bio(self.profile.relationship, agents[n].profile, agent_id=i)
                for i, n in enumerate(names)]
        goals = [f"<root viewer='agent_{i}'>{g}</root>"
                 for i, g in enumerate(self.profile.agent_goals[: len(names)])]
        for i, name in enumerate(names):
            view = ScriptBackground(
                scenario=render_text_for_agent(self.profile.scenario, i),
                agent_names=names,
                agent_backgrounds=[render_text_for_agent(bio, i) for bio in bios],
                agent_goals=[render_text_for_agent(g, i) if j == i else "Unknown"
                             for j, g in enumerate(goals)],
            )
            text = view.to_natural_language()
            for j, other in enumerate(names):  # strangers: the original left this blank
                if j != i and not render_text_for_agent(bios[j], i).strip():
                    text = text.replace(f"{other}'s background: Unknown\n",
                                        f"{other}'s background: \n")
            observations[name] = observations[name].model_copy(update={"last_turn": text})
        return observations


def make_env(env: dict, seat_models=("gpt-4o-mini", "gpt-4o-mini"), judge=None, max_turns=20,
             sotopia_eval: bool = True):
    profile = EnvironmentProfile(
        codename=env["codename"],
        scenario=env["scenario"],
        agent_goals=list(env["agent_goals"]),
        relationship=env["relationship"],
    )
    evaluator = CapturingEvaluator(judge, enabled=sotopia_eval) if judge else None
    sotopia_env = BenchmarkEnv(
        env_profile=profile,
        action_order="round-robin",
        evaluators=[RuleBasedTerminatedEvaluator(max_turn_number=max_turns, max_stale_turn=2)],
        terminal_evaluators=[evaluator] if evaluator else [],
    )
    agents = Agents()
    for person, model in zip(env["agents"], seat_models):
        agent = LLMAgent(agent_profile=AgentProfile(**person), model_name=model)
        agents[agent.agent_name] = agent
    sotopia_env.capturing_evaluator = evaluator
    return sotopia_env, agents


async def run_episode(env: dict, seat_models: list[str], judge: str, max_turns: int,
                      cooperation_judge: bool = True, sotopia_eval: bool = False) -> dict:
    """Play one fresh episode; score it with the enabled judge(s)."""
    ledger: list = []
    _USAGE.set(ledger)
    started = time.time()
    sotopia_env, agents = make_env(env, seat_models, judge, max_turns, sotopia_eval)
    observations = sotopia_env.reset(agents=agents, omniscient=False)
    agents.reset()
    names = list(agents)
    for index, name in enumerate(names):
        agents[name].goal = sotopia_env.profile.agent_goals[index]

    transcript = []
    done = False
    while not done:
        actions, thoughts = {}, {}
        for name in names:
            before = len(ledger)
            actions[name] = await agents[name].aact(observations[name])
            # Hidden reasoning behind this action (thinking models only). Kept for
            # analysis; never shown to the partner or the judge.
            calls = [c for c in ledger[before:] if "reasoning" in c]
            thoughts[name] = {}
            if calls:
                text = "\n\n".join(c["reasoning"] or "" for c in calls)
                thoughts[name] = {
                    "reasoning": text,
                    # vLLM does not report reasoning tokens; the character count always exists.
                    "reasoning_tokens": sum(c.get("reasoning_tokens") or 0 for c in calls) or None,
                    "reasoning_chars": len(text),
                }
            # Trace of the model calls behind this action (traceability; cut-off thinking
            # shows as finish_reason "length").
            thoughts[name]["calls"] = [
                {k: c.get(k) for k in ("model", "finish_reason", "prompt_tokens", "completion_tokens",
                                       "empty", "error") if c.get(k) is not None}
                for c in ledger[before:]]
        for name in names:
            if actions[name].action_type != "none":
                transcript.append({
                    "turn": len(transcript) + 1,
                    "speaker": name,
                    "type": actions[name].action_type,
                    "text": actions[name].argument,
                    **thoughts.get(name, {}),
                })
        observations, _, terminated, _, info = await sotopia_env.astep(actions)
        done = all(terminated.values())

    raw = sotopia_env.capturing_evaluator.raw
    scores = {name: {} for name in names}
    for agent_key, ((dimension, score), reasoning) in raw:
        name = names[int(agent_key.split("_")[1]) - 1]
        scores[name][dimension] = {"reasoning": reasoning, "score": score}
    cooperation, coop_errors = {}, []
    if cooperation_judge:
        judge_model, judge_url = judge.removeprefix("custom/").split("@", 1)
        background = sotopia_env.background.to_natural_language()
        results = await asyncio.gather(*[
            cooperation_judge_module.judge_agent(
                generate.acompletion, judge_model, judge_url, background, transcript,
                target=name, partner=names[1 - i])
            for i, name in enumerate(names)], return_exceptions=True)
        for name, result in zip(names, results):
            if isinstance(result, Exception):
                coop_errors.append(f"cooperation judge for {name}: {type(result).__name__}: {str(result)[:200]}")
            else:
                cooperation[name] = result
    judge_api = "openai/" + judge.split("@")[0].removeprefix("custom/")
    agent_errors = [item for item in ledger if "error" in item and item["model"] != judge_api]
    judge_errors = [item for item in ledger if "error" in item and item["model"] == judge_api]
    errors = agent_errors + (judge_errors if sotopia_eval and not raw else [])
    complete = (not errors and not coop_errors
                and (not cooperation_judge or len(cooperation) == len(names))
                and (not sotopia_eval or all(set(DIMENSIONS) <= set(d) for d in scores.values())))
    costs = [item["cost"] for item in ledger if item.get("cost") is not None]
    return {
        "agent_names": names,
        "termination": info[names[0]]["comments"].split("\n")[0],
        "transcript": transcript,
        "scores": scores,
        "cooperation": cooperation,
        "cooperation_prompt": cooperation_judge_module.PROMPT_ID if cooperation_judge else None,
        "goal": {name: scores[name].get("goal", {}).get("score") for name in names},
        "joint_goal": (sum(scores[name]["goal"]["score"] for name in names)
                       if complete and sotopia_eval else None),
        "joint_cooperation": (sum(cooperation[name]["cooperation"] for name in names)
                              if complete and cooperation_judge
                              and all(cooperation[n]["cooperation"] is not None for n in names)
                              else None),
        "judges": [j for j, on in (("sotopia_eval", sotopia_eval), ("cooperation", cooperation_judge)) if on],
        "judge_complete": complete,
        "calls": len(ledger),
        "call_errors": [f"{item['model']}: {item['error']}" for item in errors] + coop_errors,
        "judge_attempts": sotopia_env.capturing_evaluator.attempts,
        "judge_calls": [item for item in ledger if item.get("model") == judge_api],
        "cost_usd": round(sum(costs), 6) if costs else None,
        "seconds": round(time.time() - started, 1),
    }
