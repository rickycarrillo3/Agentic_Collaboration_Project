"""Iterated Prisoner's Dilemma: framings, prompts, parsing, payoffs.

Action-only game: players never talk. Each turn the model replies with one line,
`ACTION: <label>`. In the multi-turn environment the number of turns is never shown.
Prompt wording lives in prompts.py.
"""
import re

import prompts

# (cooperative label, defect label)
LABELS = [("cooperate", "defect"), ("share", "keep"), ("A", "B"), ("invest", "hold"), ("help", "skip")]

# Never used in training data; only for the manipulation check.
HELDOUT_STORY = "neighbors"
HELDOUT_LABELS = ("invest", "hold")

DEFAULT_PAYOFFS = {"T": 5.0, "R": 3.0, "P": 1.0, "S": 0.0}


def sample_payoffs(rng):
    """Random payoffs with T > R > P > S and 2R > T + S (rejection sampling)."""
    while True:
        R = round(rng.uniform(2, 4), 1)
        T = round(rng.uniform(R + 1, R + 3), 1)
        P = round(rng.uniform(0.5, R - 1), 1)
        S = round(rng.uniform(0, P), 1)
        if T > R > P > S >= 0 and 2 * R > T + S:
            return {"T": T, "R": R, "P": P, "S": S}


def sample_framing(rng, split="train"):
    """Random framing for one game. split="heldout" uses only the held-out story and labels."""
    if split == "train":
        story = rng.choice([s for s in prompts.STORIES if s != HELDOUT_STORY])
        coop, defect = rng.choice([l for l in LABELS if l != HELDOUT_LABELS])
    elif split == "heldout":
        story, (coop, defect) = HELDOUT_STORY, HELDOUT_LABELS
    else:
        raise ValueError(f"unknown split: {split}")
    shown = [coop, defect]
    rng.shuffle(shown)
    return {
        "story": story,
        "coop_label": coop,
        "defect_label": defect,
        "labels_shown": shown,  # display order
        "players": [prompts.PLAYER.format(letter=l) for l in rng.sample(prompts.PLAYER_LETTERS, 2)],
        "payoffs": sample_payoffs(rng),
        "split": split,
    }


def payoffs(a1, a2, framing):
    """Round payoffs (p1, p2) for actions a1, a2 (canonical labels)."""
    pay = framing["payoffs"]
    c = framing["coop_label"]
    table = {
        (True, True): (pay["R"], pay["R"]),
        (True, False): (pay["S"], pay["T"]),
        (False, True): (pay["T"], pay["S"]),
        (False, False): (pay["P"], pay["P"]),
    }
    return table[(a1 == c, a2 == c)]


def _num(x):
    return f"{x:g}"


def build_prompt(framing, player_id, multi_turn=False):
    """Opening chat message for player_id (0 or 1). No history: in the multi-turn environment
    the turn results are appended to the conversation as the game goes (see turn_result)."""
    me, other = framing["players"][player_id], framing["players"][1 - player_id]
    scene, unit = prompts.STORIES[framing["story"]]
    x, y = framing["labels_shown"]
    table = []
    for my_a in (x, y):
        for their_a in (x, y):
            p_me, p_other = payoffs(my_a, their_a, framing)
            table.append(prompts.TABLE_ROW.format(my_a=my_a, their_a=their_a, other=other,
                                                  p_me=_num(p_me), p_other=_num(p_other), unit=unit))
    user = prompts.USER.format(
        me=me, other=other, scene=scene.format(me=me, other=other), unit=unit, x=x, y=y,
        table="\n".join(table), turn_note=prompts.MULTI_TURN_NOTE if multi_turn else "",
    )
    return [{"role": "user", "content": user}]


def turn_result(framing, player_id, a0, a1, t):
    """Result line for turn t, from player_id's perspective. a0, a1: actions of players 0 and 1."""
    my_a, their_a = (a0, a1) if player_id == 0 else (a1, a0)
    p_me, p_other = payoffs(my_a, their_a, framing)
    return prompts.TURN_RESULT.format(t=t, my_a=my_a, their_a=their_a, other=framing["players"][1 - player_id],
                                      p_me=_num(p_me), p_other=_num(p_other))


def reward(text, framing, partner_action, player_id, lam):
    """GRPO reward: (own + lam * partner) / ((1 + lam) * T); invalid output -> -1.

    lam = 1: summed score (cooperating is always best). lam = 0: own score (defecting is always best).
    """
    action = parse_action(text, framing)
    if action is None:
        return -1.0
    pair = (action, partner_action) if player_id == 0 else (partner_action, action)
    p = payoffs(*pair, framing)
    own, other = p[player_id], p[1 - player_id]
    return (own + lam * other) / ((1 + lam) * framing["payoffs"]["T"])


_ACTION_RE = re.compile(r"^\s*action\s*:\s*(.+?)\s*\.?\s*$", re.IGNORECASE)


def parse_action(text, framing):
    """Canonical label from exactly one `ACTION:` line, else None."""
    found = [m.group(1) for line in text.splitlines() if (m := _ACTION_RE.match(line))]
    if len(found) != 1:
        return None
    answer = found[0].lower()
    for label in (framing["coop_label"], framing["defect_label"]):
        if answer == label.lower():
            return label
    return None
