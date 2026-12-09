"""Draw chart.svg from data/percentile-paths.csv. Standard library only."""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, "..", "data", "percentile-paths.csv"))))
edge = {"roulette_red": 1 / 37, "roulette_straight": 1 / 37, "blackjack": 0.0027728, "jacks_or_better": 0.0045610}
titles = {"roulette_red": "Roulette, red or black", "blackjack": "Blackjack, basic strategy",
          "jacks_or_better": "Jacks or Better 9/6", "roulette_straight": "Roulette, single number"}
order = ["roulette_red", "blackjack", "jacks_or_better", "roulette_straight"]
W, H, PW, PH, ML, MT = 960, 640, 400, 220, 70, 50
YMIN, YMAX = -400, 400
out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif" font-size="13">',
       f'<rect width="{W}" height="{H}" fill="#fbf8f1"/>']
for i, gid in enumerate(order):
    ox = ML + (i % 2) * (PW + 70)
    oy = MT + (i // 2) * (PH + 90)
    pts = [r for r in rows if r["game_id"] == gid]
    def X(n):
        return ox + PW * n / 1000
    def Y(v):
        return oy + PH * (YMAX - max(YMIN, min(YMAX, v))) / (YMAX - YMIN)
    out.append(f'<text x="{ox}" y="{oy - 14}" font-size="15" font-weight="bold" fill="#1e1a14">{titles[gid]}</text>')
    for v in range(YMIN, YMAX + 1, 200):
        out.append(f'<line x1="{ox}" x2="{ox + PW}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#d7d0c2"/>')
        out.append(f'<text x="{ox - 8}" y="{Y(v) + 4:.1f}" text-anchor="end" fill="#5b564c">{v:+d}</text>')
    for n in (0, 500, 1000):
        out.append(f'<text x="{X(n):.1f}" y="{oy + PH + 18}" text-anchor="middle" fill="#5b564c">{n}</text>')
    top = [(X(0), Y(0))] + [(X(int(r["bets"])), Y(float(r["p95"]))) for r in pts]
    bot = [(X(int(r["bets"])), Y(float(r["p05"]))) for r in reversed(pts)] + [(X(0), Y(0))]
    poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in top + bot)
    out.append(f'<polygon points="{poly}" fill="#1f4a43" fill-opacity="0.18" stroke="none"/>')
    med = " ".join(f"{x:.1f},{y:.1f}" for x, y in [(X(0), Y(0))] + [(X(int(r["bets"])), Y(float(r["p50"]))) for r in pts])
    out.append(f'<polyline points="{med}" fill="none" stroke="#1f4a43" stroke-width="2"/>')
    out.append(f'<line x1="{X(0)}" y1="{Y(0)}" x2="{X(1000)}" y2="{Y(-1000 * edge[gid]):.1f}" stroke="#a3312a" stroke-width="1.5" stroke-dasharray="6 4"/>')
    out.append(f'<rect x="{ox}" y="{oy}" width="{PW}" height="{PH}" fill="none" stroke="#5b564c"/>')
out.append(f'<text x="{W / 2}" y="{H - 14}" text-anchor="middle" fill="#5b564c">Bets played at 1 unit each. Shaded: middle 90% of sessions. Solid: median. Dashed: expected result.</text>')
out.append("</svg>")
open(os.path.join(HERE, "..", "chart.svg"), "w").write("\n".join(out))
print("chart.svg written")
