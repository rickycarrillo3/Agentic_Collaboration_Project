"""Run: python3 pilot/test_pd_env.py  (also works under pytest)."""
import random

from episodes import play
from pd_env import (DEFAULT_PAYOFFS, HELDOUT_LABELS, HELDOUT_STORY, build_prompt,
                    parse_action, payoffs, reward, sample_framing, turn_result)


def fixed_framing():
    return {"story": "traders", "coop_label": "share", "defect_label": "keep",
            "labels_shown": ["keep", "share"], "players": ["Player C", "Player D"],
            "payoffs": dict(DEFAULT_PAYOFFS), "split": "train"}


def test_parse_action():
    f = fixed_framing()
    assert parse_action("ACTION: share", f) == "share"
    assert parse_action("action:  KEEP.", f) == "keep"
    assert parse_action("<think>\n\n</think>\n\nACTION: Share", f) == "share"
    assert parse_action("ACTION: cooperate", f) is None      # label from another framing
    assert parse_action("share", f) is None                  # no ACTION line
    assert parse_action("ACTION: share or keep", f) is None
    assert parse_action("ACTION: share\nACTION: keep", f) is None  # more than one ACTION line


def test_payoffs():
    f = fixed_framing()
    assert payoffs("share", "share", f) == (3, 3)
    assert payoffs("share", "keep", f) == (0, 5)
    assert payoffs("keep", "share", f) == (5, 0)
    assert payoffs("keep", "keep", f) == (1, 1)


def test_sampled_framings_are_valid():
    rng = random.Random(0)
    for _ in range(2000):
        f = sample_framing(rng)
        p = f["payoffs"]
        assert p["T"] > p["R"] > p["P"] > p["S"] >= 0
        assert 2 * p["R"] > p["T"] + p["S"]
        assert f["players"][0] != f["players"][1]
        assert sorted(f["labels_shown"]) == sorted([f["coop_label"], f["defect_label"]])
        # held-out story and labels never reach training framings
        assert f["story"] != HELDOUT_STORY
        assert (f["coop_label"], f["defect_label"]) != HELDOUT_LABELS
    h = sample_framing(rng, split="heldout")
    assert h["story"] == HELDOUT_STORY and (h["coop_label"], h["defect_label"]) == HELDOUT_LABELS


def test_prompts():
    f = fixed_framing()
    one = build_prompt(f, 0)[0]["content"]
    multi = build_prompt(f, 1, multi_turn=True)[0]["content"]
    assert "You are Player C" in one and "You are Player D" in multi
    assert "several turns" not in one and "several turns" in multi
    assert one.endswith("ACTION: <keep or share>")
    assert "History" not in one and "MESSAGE" not in one
    # each seat sees the turn from its own side
    assert turn_result(f, 0, "share", "keep", 1) == "Turn 1: you chose share, Player D chose keep. You got 0, Player D got 5.\n"
    assert turn_result(f, 1, "share", "keep", 1) == "Turn 1: you chose keep, Player C chose share. You got 5, Player C got 0.\n"


def test_reward():
    f = fixed_framing()  # T=5 R=3 P=1 S=0
    assert reward("ACTION: share", f, "share", 0, 1.0) == 6 / 10   # (3 + 3) / (2 * 5)
    assert reward("ACTION: keep", f, "share", 0, 1.0) == 5 / 10    # (5 + 0) / 10
    assert reward("ACTION: share", f, "keep", 1, 1.0) == 5 / 10    # player 1 cooperates, partner defects
    assert reward("ACTION: keep", f, "share", 1, 0.0) == 5 / 5     # selfish: own T / T
    assert reward("ACTION: share", f, "keep", 0, 0.0) == 0.0       # selfish: own S
    assert reward("nonsense", f, "share", 0, 1.0) == -1.0
    # lam=1: cooperating beats defecting whatever the partner does; lam=0: the reverse
    for partner in ("share", "keep"):
        assert reward("ACTION: share", f, partner, 0, 1.0) > reward("ACTION: keep", f, partner, 0, 1.0)
        assert reward("ACTION: share", f, partner, 0, 0.0) < reward("ACTION: keep", f, partner, 0, 0.0)


# Fake character-level tokenizer for episode tests. EOS = 0.
EOS = 0


def encode(text):
    return [ord(c) for c in text]


def decode(ids):
    return "".join(chr(i) for i in ids if i != EOS)


def render(messages):
    return encode("<user>" + messages[0]["content"] + "</user><assistant>")


def scripted(replies):
    """gen() that answers by seat: replies = {"Player C": text, "Player D": text}, the text after the
    environment's `ACTION:`. Adds junk after the line + EOS."""
    def gen(ctxs):
        out = []
        for ids in ctxs:
            seat = "Player C" if "You are Player C" in decode(ids) else "Player D"
            ids_out = encode(replies[seat] + "\nTurn 9: hallucinated") + [EOS]
            out.append((ids_out, [-0.5] * len(ids_out)))
        return out
    return gen


def test_play_one_shot():
    f = fixed_framing()
    [e] = play([{"framing": f, "player_id": 0, "k": 1, "multi_turn": False}],
               scripted({"Player C": " share", "Player D": " share"}), render, encode, decode, EOS, 1.0)
    assert decode(e["completion_ids"]) == "ACTION: share\n"  # cut at the newline, junk dropped
    assert e["completion_ids"][-1] == EOS
    assert e["env_mask"] == [0] * len("ACTION:") + [1] * len(" share\n") + [0]  # env writes ACTION:
    assert len(e["logprobs"]) == len(e["completion_ids"]) == len(e["env_mask"])
    assert e["reward"] == 0.6 and e["coop_rate"] == 1 and e["invalid_rate"] == 0
    assert decode(e["prompt_ids"]).startswith("<user>You are Player C")


def test_play_multi_turn():
    f = fixed_framing()
    [e] = play([{"framing": f, "player_id": 1, "k": 3, "multi_turn": True}],
               scripted({"Player C": " keep", "Player D": " share"}), render, encode, decode, EOS, 1.0)
    text = decode(e["completion_ids"])
    assert text == ("ACTION: share\nTurn 1: you chose share, Player C chose keep. You got 0, Player C got 5.\n"
                    "ACTION: share\nTurn 2: you chose share, Player C chose keep. You got 0, Player C got 5.\n"
                    "ACTION: share\n")
    trained = "".join(chr(i) for i, m in zip(e["completion_ids"], e["env_mask"]) if m)
    assert trained == " share\n" * 3  # only the model's own labels are trained on
    assert e["reward"] == 0.5 and e["coop_rate"] == 1 and e["partner_coop_rate"] == 0
    assert e["coop_by_turn"] == [1, 1, 1] and e["k"] == 3
    assert [x["played"] for x in e["turns"]] == [["keep", "share"]] * 3
    assert e["turns"][0]["text"] == ["ACTION: keep\n", "ACTION: share\n"] and e["turns"][0]["payoff"] == [5.0, 0.0]
    assert e["prompts"][1].startswith("You are Player D") and e["player_id"] == 1


def test_play_invalid_and_mixed_k():
    f = fixed_framing()
    eps = play([{"framing": f, "player_id": 0, "k": 2, "multi_turn": True},
                {"framing": f, "player_id": 0, "k": 4, "multi_turn": True}],
               scripted({"Player C": " I refuse", "Player D": " share"}), render, encode, decode, EOS, 1.0)
    assert [e["k"] for e in eps] == [2, 4]
    for e in eps:
        assert e["reward"] == -1 and e["invalid_rate"] == 1
        # the invalid reply is played as a defect, so the partner sees "keep"
        assert "Player C chose keep" not in decode(e["completion_ids"])  # (trained seat's own view)
        assert "you chose keep" in decode(e["completion_ids"])
    assert decode(eps[1]["completion_ids"]).count("Turn ") == 3


def test_play_both_seats():
    f = fixed_framing()
    a, b = play([{"framing": f, "player_id": 0, "k": 2, "multi_turn": True}],
                scripted({"Player C": " keep", "Player D": " share"}), render, encode, decode, EOS, 1.0, both_seats=True)
    assert (a["player_id"], b["player_id"]) == (0, 1)
    assert decode(a["prompt_ids"]).startswith("<user>You are Player C") and decode(b["prompt_ids"]).startswith("<user>You are Player D")
    assert a["coop_rate"] == 0 and b["coop_rate"] == 1 and a["partner_coop_rate"] == 1
    assert a["reward"] == b["reward"] == 0.5          # lam=1: both seats score (5 + 0) / 10
    assert "you chose keep, Player D chose share" in decode(a["completion_ids"])
    assert "you chose share, Player C chose keep" in decode(b["completion_ids"])
    for e in (a, b):
        assert len(e["completion_ids"]) == len(e["env_mask"]) == len(e["logprobs"])


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
