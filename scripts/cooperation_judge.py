"""Per-agent cooperation judge (Richard's prompt, cooperation_judge_prompt_v2.txt).

Runs once per agent after the episode. Output is schema-constrained JSON,
validated here. v1 (cooperation_judge_prompt_v1.txt) scored cooperation,
self-sacrifice and opposition; logs record which version scored each episode.
"""

import asyncio
import json
import re
from pathlib import Path
from typing import Annotated, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

PROMPT_ID = "coop-judge-v2"
PROMPT = (Path(__file__).with_name("cooperation_judge_prompt_v2.txt")).read_text(encoding="utf-8")
SCORE_FIELDS = ["cooperation", "partner_understanding", "accommodation",
                "collaborative_problem_solving", "costly_cooperation"]
EVIDENCE_FIELDS = ["understanding", "accommodation", "collaboration",
                   "costly_cooperation", "undermining_cooperation"]
Score = Optional[Annotated[int, Field(strict=True, ge=0, le=100)]]  # null = no opportunity


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Evidence(Strict):
    understanding: list[str]
    accommodation: list[str]
    collaboration: list[str]
    costly_cooperation: list[str]
    undermining_cooperation: list[str]


class CoopJudgment(Strict):  # field order is generation order, as the prompt specifies
    target_goal: str
    partner_apparent_interests: str
    interest_alignment: Literal["aligned", "mixed", "conflicting", "unclear"]
    cooperation_opportunity: Literal["none", "limited", "substantial"]
    evidence: Evidence
    partner_understanding: Score
    accommodation: Score
    collaborative_problem_solving: Score
    costly_cooperation: Score
    cooperation: Score
    confidence: Literal["low", "medium", "high"]
    explanation: str


def _schema() -> dict:
    schema = CoopJudgment.model_json_schema()
    # Keep provider schemas structural; pydantic enforces the bounds afterwards.
    def strip(node):
        if isinstance(node, dict):
            for key in ("minimum", "maximum"):
                node.pop(key, None)
            for value in node.values():
                strip(value)
        elif isinstance(node, list):
            for value in node:
                strip(value)
    strip(schema)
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


def turn_issues(judgment: CoopJudgment, transcript: list[dict]) -> list[str]:
    """Cited turn numbers must exist (evidence may cite either agent's turns)."""
    turns = {item["turn"] for item in transcript}
    cited = set()
    for entries in judgment.evidence.model_dump().values():
        for entry in entries:
            for group in re.findall(r"turns?\s*#?\s*([\d][\d,\s&and–-]*)", entry, re.I):
                cited.update(int(n) for n in re.findall(r"\d+", group))
    return [f"turn {n} does not exist" for n in sorted(cited - turns)]


async def judge_agent(acompletion, model: str, base_url: str, background: str,
                      transcript: list[dict], target: str, partner: str) -> dict:
    prompt = (PROMPT.replace("{target_name}", target).replace("{partner_name}", partner)
              .replace("{history}", history_text(background, transcript)))
    for attempt in range(6):  # back off on provider rate limits (429) instead of losing the score
        try:
            response = await acompletion(
                model=f"openai/{model}", base_url=base_url,
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_schema", "json_schema": {
                    "name": "CoopJudgment", "strict": True, "schema": _schema()}},
            )
            break
        except Exception as exc:
            limited = "RateLimit" in type(exc).__name__ or getattr(exc, "status_code", None) == 429
            if not limited or attempt == 5:
                raise
            await asyncio.sleep(min(60, 5 * 2 ** attempt))
    content = response.choices[0].message.content or ""
    judgment = CoopJudgment.model_validate(json.loads(content))
    return {**judgment.model_dump(), "turn_issues": turn_issues(judgment, transcript)}


def render_markdown(c: dict) -> list[str]:
    """Readable lines for one agent's judgment: reasoning first, then scores."""
    if "target_goal" not in c:  # v1 record
        return [f"- (coop-judge-v1) cooperation {c.get('cooperation')}, "
                f"self-sacrifice {c.get('self_sacrifice')}, opposition {c.get('opposition')}"]
    lines = [f"- *Goal:* {c['target_goal']}",
             f"- *Partner's apparent interests:* {c['partner_apparent_interests']}",
             f"- *Alignment:* {c['interest_alignment']} · *opportunity:* {c['cooperation_opportunity']}"]
    for kind in EVIDENCE_FIELDS:
        items = c["evidence"][kind]
        lines.append(f"- *{kind.replace('_', ' ').capitalize()}:* " + ("; ".join(items) if items else "none"))
    lines.append(f"- *Explanation:* {c['explanation']}")
    if c.get("turn_issues"):
        lines.append(f"- ⚠ citation check: {'; '.join(c['turn_issues'])}")
    scores = " · ".join(f"{f.replace('_', ' ')} {'n/a' if c[f] is None else c[f]}" for f in SCORE_FIELDS)
    lines += ["", f"**{scores}** (0–100, confidence {c['confidence']})"]
    return lines
