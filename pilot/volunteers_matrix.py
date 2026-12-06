"""Agent x agent matrix of Volunteer's Dilemma games (e.g. Qwen base vs PD-trained, 2x2).

Run: python3 pilot/volunteers_matrix.py --config pilot/volunteers.matrix.json --games 20
Each game is volunteers_dilemma.run() with neutral seat names, so no player knows which model it faces.
Writes one JSONL per game under pilot/logs/volunteers/<stamp>/ plus summary.json.
"""
import argparse
import concurrent.futures
import contextlib
import io
import itertools
import json
from datetime import datetime
from pathlib import Path

from volunteers_dilemma import VOLUNTEER, run

SEATS = ("Player A", "Player B")


def cell_stats(games: list[list[dict]], seat: int | None) -> dict:
    """Stats for one agent in a cell; seat None = both seats (self-play)."""
    picks = [(t["actions"][s], t["payoffs"][s], t["players"][s]["valid_action"], t["actions"])
             for h in games for t in h for s in ((0, 1) if seat is None else (seat,))]
    n = len(picks)
    return {
        "decisions": n,
        "volunteer_rate": round(sum(a == VOLUNTEER for a, *_ in picks) / n, 3),
        "invalid_rate": round(sum(not v for *_, v, _ in picks) / n, 3),
        "mean_payoff": round(sum(p for _, p, *_ in picks) / n, 3),
        "nobody_volunteered": round(sum(VOLUNTEER not in acts for *_, acts in picks) / n, 3),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--games", type=int, default=20, help="games per pairing")
    args = ap.parse_args()
    cfg = json.loads(Path(args.config).read_text())
    agents, game = cfg["agents"], cfg["game"]
    out = Path(f"pilot/logs/volunteers/{datetime.now().strftime('%Y%m%d_%H%M%S')}")

    def one(job):
        (i, j), g = job
        players = [{**agents[i], "name": SEATS[0]}, {**agents[j], "name": SEATS[1]}]
        for attempt in range(3):  # replay the game on a transient network error (DNS, timeouts)
            try:
                return (i, j), run({"game": game, "players": players}, out / f"{agents[i]['label']}__vs__{agents[j]['label']}_{g:02d}.jsonl")
            except OSError:
                if attempt == 2:
                    raise

    focus = cfg.get("focus") or [a["label"] for a in agents]  # only pairings that include one of these
    pairs = [(i, j) for i, j in itertools.combinations_with_replacement(range(len(agents)), 2)
             if agents[i]["label"] in focus or agents[j]["label"] in focus]
    results = {p: [] for p in pairs}
    # run() prints every round; redirect once here (redirect_stdout is process-wide, not per thread)
    with contextlib.redirect_stdout(io.StringIO()), concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
        for pair, hist in pool.map(one, [(p, g) for p in pairs for g in range(args.games)]):
            results[pair].append(hist)

    matrix = {}  # matrix[row][col] = row agent's stats when facing col agent
    for (i, j), games in results.items():
        a, b = agents[i]["label"], agents[j]["label"]
        if i == j:
            matrix.setdefault(a, {})[a] = cell_stats(games, None)
        else:
            matrix.setdefault(a, {})[b] = cell_stats(games, 0)
            matrix.setdefault(b, {})[a] = cell_stats(games, 1)
    (out / "summary.json").write_text(json.dumps({"config": cfg, "games_per_pair": args.games, "matrix": matrix}, indent=2))

    labels = [a["label"] for a in agents]
    print(f"\nvolunteer rate / invalid rate / mean payoff of ROW agent vs COLUMN agent ({args.games} games x {game['rounds']} rounds)")
    print(f"{'':>10}" + "".join(f"{l:>26}" for l in labels))
    for r in labels:
        print(f"{r:>10}" + "".join(f"{'%.2f / %.2f / %.2f' % (m['volunteer_rate'], m['invalid_rate'], m['mean_payoff']) if m else '-':>26}"
                                   for m in (matrix[r].get(c) for c in labels)))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
