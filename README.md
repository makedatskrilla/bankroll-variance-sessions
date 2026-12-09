# Casino variance and bankroll: what a session really looks like

Exact session results and risk of ruin for six common casino bets at flat 1 unit stakes: European roulette red or black, European roulette single number, blackjack with basic strategy, Jacks or Better 9/6 and two dice bets at a 0.1% edge.

Live page: https://makedatskrilla.github.io/bankroll-variance-sessions/

## Per bet

| Bet | House edge | SD per bet | Bets until edge equals 1 SD |
| --- | ---: | ---: | ---: |
| Roulette, red or black | 2.703% | 1.000 | 1,368 |
| Roulette, single number | 2.703% | 5.838 | 46,656 |
| Blackjack, 6 decks S17 DAS LS, basic strategy | 0.277% | 1.142 | 169,494 |
| Jacks or Better 9/6, best play | 0.456% | 4.418 | 938,101 |
| Dice roll over 50.00, 0.1% edge | 0.100% | 0.999 | 998,201 |
| Dice roll over 90.00, 0.1% edge | 0.100% | 2.997 | 8,983,007 |

## Selected results

| Bet | Ahead after 1,000 bets | Broke within 1,000 bets on 50 units |
| --- | ---: | ---: |
| Roulette, red or black | 18.8% | 34.7% |
| Roulette, single number | 45.1% | 81.9% |
| Blackjack, basic strategy | 46.6% | 18.2% |
| Jacks or Better 9/6 | 34.6% | 54.4% |
| Dice 2x, 0.1% edge | 48.6% | 11.3% |
| Dice 10x, 0.1% edge | 47.3% | 59.4% |

## Files

| File | What it holds |
| --- | --- |
| `data/per-bet-outcomes.csv` | Net result and probability of every outcome for the six bets. |
| `data/per-bet-stats.csv` | House edge, variance, SD, win rate, biggest win, bets until the edge equals one SD. |
| `data/session-results.csv` | Exact session results for 100, 1,000 and 5,000 bets with percentiles. |
| `data/risk-of-ruin.csv` | Chance of going broke within 1,000 bets for bankrolls of 20, 50, 100 and 200 units. |
| `data/percentile-paths.csv` | 5th, 50th and 95th percentile every 50 bets. |
| `data/jacks-or-better-9-6-hands.csv` | Final hand counts for 9/6 Jacks or Better with best play. |
| `code/variance.py` | Outcome tables, exact session distributions (FFT convolution or binomial) and the ruin simulation. |
| `code/build_data.py` | Rebuilds every CSV. |
| `code/make_chart.py` | Draws `chart.svg`. |

## Rebuild

```
pip install numpy scipy
cd code
python build_data.py
python make_chart.py
```

Takes under a minute. The ruin simulation uses 100,000 sessions per bet with a fixed seed, so the output is identical on every run.

## Checks

- Blackjack variance 1.303 and edge 0.277% match the figures under the Wizard of Odds table the outcomes come from. https://wizardofodds.com/games/blackjack/appendix/4/
- The 9/6 hand counts give a return of 99.5439%, the 0.99543904 Wizard of Odds publishes.
- For red or black the simulated risk of ruin agrees with an exact state model within 1.5 standard errors on every bankroll.

## Related

- Kaggle dataset: https://www.kaggle.com/datasets/makedatskrilla/casino-session-variance-and-risk-of-ruin
- Kaggle notebook: https://www.kaggle.com/code/makedatskrilla/how-big-a-bankroll-casino-variance-in-python
- House Edge Index, sourced house edge and RTP figures: https://makedatskrilla.github.io/house-edge-index/
- Video Poker Paytables: https://makedatskrilla.github.io/video-poker-paytables/
- Provably Fair Dice: https://makedatskrilla.github.io/provably-fair-dice/

## License

Data, code and text: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See `LICENSE`.

Probabilities and long run figures only. Not affiliated with any casino and not advice to play.
