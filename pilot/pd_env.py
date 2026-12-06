"""Iterated Prisoner's Dilemma: framings, prompts, parsing, payoffs.

Action-only game: players never talk. Each turn the model replies with one line,
`ACTION: <label>`. The number of rounds is never shown to the players.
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
        "n_rounds": rng.randint(5, 10),  # never shown to players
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


def build_prompt(framing, history, player_id):
    """Chat messages for player_id (0 or 1). history: list of (action_p0, action_p1) per past round."""
    me, other = framing["players"][player_id], framing["players"][1 - player_id]
    scene, unit = prompts.STORIES[framing["story"]]
    x, y = framing["labels_shown"]

    table = []
    for my_a in (x, y):
        for their_a in (x, y):
            p_me, p_other = payoffs(my_a, their_a, framing)
            table.append(prompts.TABLE_ROW.format(my_a=my_a, their_a=their_a, other=other,
                                                  p_me=_num(p_me), p_other=_num(p_other), unit=unit))

    hist = []
    for i, round_actions in enumerate(history, 1):
        my_a, their_a = round_actions if player_id == 0 else round_actions[::-1]
        p_me, p_other = payoffs(my_a, their_a, framing)
        hist.append(prompts.HISTORY_ROW.format(i=i, my_a=my_a, their_a=their_a, other=other,
                                               p_me=_num(p_me), p_other=_num(p_other)))

    user = prompts.USER.format(
        me=me, other=other, scene=scene.format(me=me, other=other), unit=unit, x=x, y=y,
        table="\n".join(table), history="\n".join(hist) or prompts.NO_HISTORY, round=len(history) + 1,
    )
    return [{"role": "user", "content": user}]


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
