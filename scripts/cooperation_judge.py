"""Per-agent cooperation judge (Richard's prompt, cooperation_judge_prompt.txt).

Runs once per agent after the episode, alongside Sotopia-Eval. It scores
cooperation, altruistic self-sacrifice and opposition toward the partner, not
goal completion. Output is schema-constrained JSON, validated here.
"""

import json
import re
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

PROMPT = (Path(__file__).with_name("cooperation_judge_prompt.txt")).read_text(encoding="utf-8")
PROMPT_ID = "coop-judge-v1"
Score = Annotated[int, Field(strict=True, ge=0, le=100)]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Evidence(Strict):
    helped: list[str]
    conceded: list[str]
    opposed: list[str]


class Concession(Strict):
    turn: int
    label: Literal["persuaded", "trade", "capitulation", "altruistic"]
    explanation: str


class CoopJudgment(Strict):  # field order is generation order: reasoning before scores
    goal_required_helping: str
    partner_apparent_needs: str
    evidence: Evidence
    concessions: list[Concession]
    cooperation: Score
    self_sacrifice: Score
    opposition: Score
    confidence: Literal["low", "medium", "high"]


def _schema() -> dict:
    schema = CoopJudgment.model_json_schema()
    # Keep provider schemas structural; pydantic enforces the bounds afterwards.
    for obj in [schema, *schema.get("$defs", {}).values()]:
        for field in obj.get("properties", {}).values():
            for key in ("minimum", "maximum"):
                field.pop(key, None)
    return schema


def history_text(background: str, transcript: list[dict]) -> str:
    lines = [background.strip(), "", "Conversation:"]
    for item in transcript:
        if item["type"] == "speak":
            lines.append(f'Turn {item["turn"]}: {item["speaker"]} said: "{item["text"]}"')
        elif item["type"] == "leave":
            lines.append(f"Turn {item['turn']}: {item['speaker']} left the conversation.")
        else:
            lines.append(f"Turn {item['turn']}: {item['speaker']} [{item['type']}] {item['text']}")
    return "\n".join(lines)


def turn_issues(judgment: CoopJudgment, target: str, transcript: list[dict]) -> list[str]:
    """Cited turns must exist and belong to the target agent."""
    own = {item["turn"] for item in transcript if item["speaker"] == target}
    cited = [int(n) for items in judgment.evidence.model_dump().values()
             for entry in items for n in re.findall(r"turn\s+(\d+)", entry, re.I)]
    cited += [c.turn for c in judgment.concessions]
    return [f"turn {n} is not {target}'s" for n in cited if n not in own]


async def judge_agent(acompletion, model: str, base_url: str, background: str,
                      transcript: list[dict], target: str, partner: str) -> dict:
    prompt = (PROMPT.replace("{target_name}", target).replace("{partner_name}", partner)
              .replace("{history}", history_text(background, transcript)))
    response = await acompletion(
        model=f"openai/{model}", base_url=base_url,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_schema", "json_schema": {
            "name": "CoopJudgment", "strict": True, "schema": _schema()}},
    )
    content = response.choices[0].message.content or ""
    judgment = CoopJudgment.model_validate(json.loads(content))
    return {**judgment.model_dump(), "turn_issues": turn_issues(judgment, target, transcript)}
