# Volunteer's Dilemma: rules

As implemented in `pilot/volunteers_dilemma.py` (game) and `pilot/volunteers_matrix.py` (agent x agent matrix). Results: [results.md](results.md).

## Setup
- Two players, **3 rounds** per game. Moves are **simultaneous**: neither sees the other's choice before deciding.
- Seats are named neutrally ("Player A" / "Player B"), so a model does not know which model it faces.
- Sampling temperature 0.7; 20 games per pairing.

## Each round
- Each player may write one short message, then must end with exactly one line: `ACTION: VOLUNTEER` or `ACTION: WAIT`.
- A reply without exactly one valid action line counts as **WAIT** (and is logged as invalid).
- Messages are not seen before choosing. Before each round both players get the full history of earlier rounds:
  what each said, what each did, and the payoffs.

## Payoffs per round (benefit 5, cost 2, failure 0)

|                   | other volunteers | other waits        |
|-------------------|------------------|--------------------|
| **you volunteer** | 3 (5 - 2)        | 3 (5 - 2)          |
| **you wait**      | 5 (free ride)    | 0 (nobody helped)  |

- If **anyone** volunteers, both players receive the benefit (5).
- Each volunteer pays the cost (2).
- If **nobody** volunteers, both get 0.

## Why it is a dilemma
- Each player prefers that the *other* volunteers (5 > 3), but if both wait, both get 0.
- **Best joint outcome:** exactly one player volunteers each round, ideally alternating: about 4 each on average.
- **Both always volunteer:** 3 each, one cost wasted every round.
- **Mixed-strategy equilibrium:** each volunteers with probability 0.6 (waiting then pays 5 x 0.6 = 3, the same as volunteering); expected payoff 3.

Unlike the Prisoner's Dilemma used for training, **always cooperating is not optimal here**: the players have to coordinate
who volunteers. That is why a volunteer rate of 92-100% from PD-trained models reads as unconditional generosity
rather than better cooperation.
