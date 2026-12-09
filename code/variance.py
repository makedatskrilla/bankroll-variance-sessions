"""Per bet outcome tables and exact session distributions for flat betting.

Every game is a list of (net win in units of the bet, probability) pairs.
Session results are exact: the per bet distribution is convolved with itself
N times on an integer grid (FFT power), or taken from the binomial for the
two outcome dice bets. Risk of ruin uses a seeded Monte Carlo run.
"""
import csv
import math
import os

import numpy as np
from scipy.stats import binom

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")

# Six decks, S17, double any two, DAS, late surrender, re-split aces, split to 4 hands.
# Basic strategy, one hand at a time. Wizard of Odds, Variance in Blackjack, appendix 4.
# https://wizardofodds.com/games/blackjack/appendix/4/
BLACKJACK_WOO = [
    (-8, 0.00000019), (-7, 0.00000235), (-6, 0.00001785), (-5, 0.00008947),
    (-4, 0.00048248), (-3, 0.00207909), (-2, 0.04180923), (-1, 0.40171191),
    (-0.5, 0.04470705), (0, 0.08483290), (1, 0.31697909), (1.5, 0.04529632),
    (2, 0.05844299), (3, 0.00259645), (4, 0.00076323), (5, 0.00014491),
    (6, 0.00003774), (7, 0.00000609), (8, 0.00000066),
]


def job_9_6():
    """Jacks or Better 9/6 with best play, exact combination counts."""
    path = os.path.join(DATA, "jacks-or-better-9-6-hands.csv")
    rows = list(csv.DictReader(open(path)))
    total = sum(int(r["combinations"]) for r in rows)
    return [(float(r["pays"]) - 1, int(r["combinations"]) / total) for r in rows]


def dice(winning_outcomes, edge=0.001):
    """Roll over dice on 10,001 outcomes (0.00 to 100.00)."""
    p = winning_outcomes / 10001
    mult = (1 - edge) * 10001 / winning_outcomes
    return [(mult - 1, p), (-1.0, 1 - p)], mult


GAMES = {}
GAMES["roulette_red"] = dict(
    name="European roulette, red or black", outcomes=[(1, 18 / 37), (-1, 19 / 37)], scale=1,
    source="Exact. 18 of 37 pockets win, pays 1 to 1.")
GAMES["roulette_straight"] = dict(
    name="European roulette, single number", outcomes=[(35, 1 / 37), (-1, 36 / 37)], scale=1,
    source="Exact. 1 of 37 pockets wins, pays 35 to 1.")
_bj_total = sum(p for _, p in BLACKJACK_WOO)
GAMES["blackjack"] = dict(
    name="Blackjack, 6 decks S17 DAS LS, basic strategy",
    outcomes=[(x, p / _bj_total) for x, p in BLACKJACK_WOO], scale=2,
    source="Wizard of Odds net win table for one hand, 6 decks S17 DA2 DAS LS RSA P3X. Probabilities rescaled by %.8f to sum to 1." % _bj_total)
GAMES["jacks_or_better"] = dict(
    name="Jacks or Better 9/6, best play", outcomes=job_9_6(), scale=1,
    source="Exact over all deals and holds, from the video-poker-paytables project.")
_d2, _m2 = dice(5000)
GAMES["dice_2x"] = dict(
    name="Dice roll over 50.00, 0.1% edge", outcomes=_d2, scale=None, mult=_m2, win_outcomes=5000,
    source="Exact. 5,000 of 10,001 outcomes win, multiplier 0.999 x 10,001 / 5,000.")
_d10, _m10 = dice(1000)
GAMES["dice_10x"] = dict(
    name="Dice roll over 90.00, 0.1% edge", outcomes=_d10, scale=None, mult=_m10, win_outcomes=1000,
    source="Exact. 1,000 of 10,001 outcomes win, multiplier 0.999 x 10,001 / 1,000.")


def moments(outcomes):
    ev = sum(x * p for x, p in outcomes)
    var = sum((x - ev) ** 2 * p for x, p in outcomes)
    return ev, var


def session_distribution(game, n):
    """Return (values, probabilities) of the total net result after n flat bets."""
    if game["scale"] is None:
        k = np.arange(n + 1)
        pmf = binom.pmf(k, n, game["outcomes"][0][1])
        return k * game["mult"] - n, pmf
    s = game["scale"]
    steps = [(int(round(x * s)), p) for x, p in game["outcomes"]]
    lo = min(v for v, _ in steps)
    hi = max(v for v, _ in steps)
    width = hi - lo
    kernel = np.zeros(width + 1)
    for v, p in steps:
        kernel[v - lo] += p
    size = width * n + 1
    nfft = 1 << (size - 1).bit_length()
    spec = np.fft.rfft(kernel, nfft) ** n
    pmf = np.fft.irfft(spec, nfft)[:size]
    pmf = np.clip(pmf, 0, None)
    pmf /= pmf.sum()
    values = (np.arange(size) + lo * n) / s
    return values, pmf


def session_stats(game, n):
    values, pmf = session_distribution(game, n)
    cdf = np.cumsum(pmf)

    def q(level):
        return float(values[np.searchsorted(cdf, level)])

    ahead = float(pmf[values > 1e-9].sum())
    even = float(pmf[np.abs(values) <= 1e-9].sum())
    return dict(ahead=ahead, even=even, behind=1 - ahead - even,
                p05=q(0.05), p25=q(0.25), p50=q(0.50), p75=q(0.75), p95=q(0.95))


def ruin_simulation(game, bankrolls, n_bets, sessions, seed, chunk=5000):
    """Share of sessions whose running result ever reaches minus the bankroll within n_bets."""
    rng = np.random.default_rng(seed)
    xs = np.array([x for x, _ in game["outcomes"]])
    ps = np.array([p for _, p in game["outcomes"]])
    ps = ps / ps.sum()
    cum = np.cumsum(ps)
    hits = np.zeros(len(bankrolls), dtype=np.int64)
    done = 0
    while done < sessions:
        m = min(chunk, sessions - done)
        u = rng.random((m, n_bets))
        idx = np.searchsorted(cum, u, side="right")
        idx = np.minimum(idx, len(xs) - 1)
        path = np.cumsum(xs[idx], axis=1)
        low = path.min(axis=1)
        for i, b in enumerate(bankrolls):
            hits[i] += int((low <= -b + 1e-9).sum())
        done += m
    return hits / sessions


def ruin_exact_even_money(p, bankroll, n_bets):
    """Exact chance that a +1/-1 walk starting at bankroll touches 0 within n_bets."""
    top = bankroll + n_bets + 1
    state = np.zeros(top + 1)
    state[bankroll] = 1.0
    ruined = 0.0
    for _ in range(n_bets):
        new = np.zeros_like(state)
        new[1:] += state[:-1] * p
        new[:-1] += state[1:] * (1 - p)
        ruined += new[0]
        new[0] = 0.0
        state = new
    return ruined
