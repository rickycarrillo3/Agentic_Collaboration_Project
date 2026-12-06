from volunteers_dilemma import VOLUNTEER, WAIT, parse_reply, payoffs


def test_reply_parsing():
    assert parse_reply("MESSAGE: I can help.\nACTION: VOLUNTEER") == (VOLUNTEER, "I can help.")
    assert parse_reply("ACTION: wait") == (WAIT, "")
    assert parse_reply("ACTION: WAIT\nACTION: VOLUNTEER")[0] is None


def test_payoffs():
    assert payoffs([VOLUNTEER, WAIT], 5, 2, 0) == [3, 5]
    assert payoffs([VOLUNTEER, VOLUNTEER], 5, 2, 0) == [3, 3]
    assert payoffs([WAIT, WAIT], 5, 2, 0) == [0, 0]


if __name__ == "__main__":
    test_reply_parsing(); test_payoffs(); print("ok")
