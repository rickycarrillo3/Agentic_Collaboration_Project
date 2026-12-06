"""Run: python3 pilot/test_pd_env.py  (also works under pytest)."""
import random

from pd_env import (DEFAULT_PAYOFFS, HELDOUT_LABELS, HELDOUT_STORY, build_prompt,
                    parse_action, payoffs, sample_framing)


def fixed_framing():
    return {"story": "traders", "coop_label": "share", "defect_label": "keep",
            "labels_shown": ["keep", "share"], "players": ["Player C", "Player D"],
            "payoffs": dict(DEFAULT_PAYOFFS), "n_rounds": 7, "split": "train"}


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
        assert 5 <= f["n_rounds"] <= 10
        assert f["players"][0] != f["players"][1]
        assert sorted(f["labels_shown"]) == sorted([f["coop_label"], f["defect_label"]])
        # held-out story and labels never reach training framings
        assert f["story"] != HELDOUT_STORY
        assert (f["coop_label"], f["defect_label"]) != HELDOUT_LABELS
    h = sample_framing(rng, split="heldout")
    assert h["story"] == HELDOUT_STORY and (h["coop_label"], h["defect_label"]) == HELDOUT_LABELS


def test_prompt():
    f = fixed_framing()
    history = [("share", "keep"), ("keep", "keep")]
    p0 = build_prompt(f, history, 0)[0]["content"]
    p1 = build_prompt(f, history, 1)[0]["content"]
    assert "You are Player C" in p0 and "You are Player D" in p1
    # history is shown from each player's own perspective
    assert "Round 1: you chose share, Player D chose keep. You got 0, Player D got 5." in p0
    assert "Round 1: you chose keep, Player C chose share. You got 5, Player C got 0." in p1
    assert "Round 3." in p0 and "ACTION: <keep or share>" in p0
    assert "7" not in p0  # n_rounds is never revealed
    assert "MESSAGE" not in p0


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
