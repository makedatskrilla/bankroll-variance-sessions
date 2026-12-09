"""Rebuild every CSV in data/ and the chart. Python 3 with numpy and scipy."""
import csv
import math
import os

import numpy as np

from variance import GAMES, DATA, moments, session_stats, ruin_simulation, ruin_exact_even_money

SEED = 20261209
SESSIONS = 100_000
RUIN_BETS = 1000
BANKROLLS = [20, 50, 100, 200]
LENGTHS = [100, 1000, 5000]


def write(name, header, rows):
    with open(os.path.join(DATA, name), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def r(x, d=4):
    return f"{x:.{d}f}"


rows = []
for gid, g in GAMES.items():
    ev, var = moments(g["outcomes"])
    sd = math.sqrt(var)
    hit = sum(p for x, p in g["outcomes"] if x > 0)
    big = max(x for x, _ in g["outcomes"])
    rows.append([gid, g["name"], r(-ev * 100), r(var), r(sd), r(hit * 100, 2), r(big, 4),
                 f"{(sd / -ev) ** 2:.0f}", g["source"]])
write("per-bet-stats.csv",
      ["game_id", "game", "house_edge_pct", "variance_per_bet", "sd_per_bet", "win_rate_pct",
       "biggest_net_win", "bets_until_edge_equals_1_sd", "source"], rows)

rows = []
for gid, g in GAMES.items():
    ev, var = moments(g["outcomes"])
    for n in LENGTHS:
        s = session_stats(g, n)
        rows.append([gid, n, r(ev * n, 2), r(math.sqrt(var * n), 2), r(s["ahead"] * 100, 2),
                     r(s["even"] * 100, 2), r(s["behind"] * 100, 2),
                     r(s["p05"], 2), r(s["p25"], 2), r(s["p50"], 2), r(s["p75"], 2), r(s["p95"], 2)])
write("session-results.csv",
      ["game_id", "bets", "expected_result", "sd_of_result", "ahead_pct", "even_pct", "behind_pct",
       "p05", "p25", "p50", "p75", "p95"], rows)

rows = []
for k, (gid, g) in enumerate(GAMES.items()):
    shares = ruin_simulation(g, BANKROLLS, RUIN_BETS, SESSIONS, SEED + k)
    for b, s in zip(BANKROLLS, shares):
        se = math.sqrt(s * (1 - s) / SESSIONS)
        exact = ""
        if gid == "roulette_red":
            exact = r(ruin_exact_even_money(18 / 37, b, RUIN_BETS) * 100, 2)
        rows.append([gid, b, RUIN_BETS, SESSIONS, r(s * 100, 2), r(se * 100, 2), exact])
write("risk-of-ruin.csv",
      ["game_id", "bankroll_units", "bets", "sessions", "busted_pct", "std_error_pct", "exact_pct"], rows)

rows = []
for gid in ["roulette_red", "blackjack", "jacks_or_better", "roulette_straight"]:
    g = GAMES[gid]
    for n in list(range(50, 1001, 50)):
        s = session_stats(g, n)
        rows.append([gid, n, r(s["p05"], 2), r(s["p50"], 2), r(s["p95"], 2)])
write("percentile-paths.csv", ["game_id", "bets", "p05", "p50", "p95"], rows)
rows = []
for gid, g in GAMES.items():
    for x, p in g["outcomes"]:
        rows.append([gid, f"{x:.10g}", f"{p:.12g}"])
write("per-bet-outcomes.csv", ["game_id", "net_win", "probability"], rows)
print("outcomes written")
print("done")
