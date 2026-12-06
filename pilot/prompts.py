"""All PD prompt text. Edit wording here; game logic lives in pd_env.py.

Placeholders are filled with str.format. Keep the final `ACTION: <...>` line:
parse_action() depends on it.
"""

# Story key -> (scene, unit). {me} is the player, {other} the partner.
# "neighbors" is the held-out story (see HELDOUT_STORY in pd_env.py): never used in training.
STORIES = {
    "business_deal": ("{me} and {other} run two small firms working on a joint contract. "
                      "Each turn, each firm decides how to act on the deal.", "thousand dollars of profit"),
    "roommates": ("{me} and {other} are roommates sharing household chores. "
                  "Each turn (one week), each decides how to handle their share.", "hours of free time"),
    "labs": ("{me} and {other} lead two research labs that could share data. "
             "Each turn (one project cycle), each lab decides what to do with its data.", "research credits"),
    "traders": ("{me} and {other} are trading partners exchanging goods. "
                "Each turn (one shipment), each decides how to handle their side of the trade.", "gold coins"),
    "fishing": ("{me} and {other} fish the same lake. "
                "Each turn (one season), each decides how to fish.", "crates of fish"),
    "bakeries": ("{me} and {other} own the only two bakeries in town. "
                 "Each turn (one month), each decides how to set prices.", "hundred dollars of profit"),
    "startups": ("{me} and {other} run two startups sharing one marketing channel. "
                 "Each turn (one quarter), each decides how to use it.", "thousand new customers"),
    "neighbors": ("{me} and {other} are neighbors drawing water from one shared well. "
                  "Each turn (one week), each decides how to use the well.", "barrels of water"),
}

# Players are "Player <letter>". A and B are left out: they are also an action-label pair.
PLAYER_LETTERS = "CDEFGHJKLMNPQRSTUVWXYZ"
PLAYER = "Player {letter}"

# One line of the payoff table. {x}/{y} below are the two actions in display order.
TABLE_ROW = "- You choose {my_a}, {other} chooses {their_a}: you get {p_me}, {other} gets {p_other} {unit}."

# Environment text after each turn (multi-turn only). Not trained on: the model only writes ACTION lines.
TURN_RESULT = "Turn {t}: you chose {my_a}, {other} chose {their_a}. You got {p_me}, {other} got {p_other}.\n"

# Extra instructions for the multi-turn environment. Never say how many turns there are.
MULTI_TURN_NOTE = ("\n\nThe game lasts several turns. After each line you write, you will see both players' "
                   "choices and payoffs for that turn. Then write your next line, in the same format.")

# The full user message. Never mention how many turns remain or who the partner is.
USER = """You are {me}. {scene}

Each turn you and {other} choose at the same time, without talking. The actions are: {x} or {y}.

Payoffs per turn, in {unit}:
{table}{turn_note}

Reply with exactly one line:
ACTION: <{x} or {y}>"""
