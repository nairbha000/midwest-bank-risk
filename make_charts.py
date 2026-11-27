"""Build the README charts from the SQL outputs."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).parent
OUT, CH = ROOT / "outputs", ROOT / "charts"
BLUE, GRAY, TEXT, SUB = "#257de0", "#b8b8b8", "#191919", "#666666"
plt.rcParams.update({"font.size": 11, "axes.edgecolor": "#cccccc", "axes.labelcolor": SUB,
                     "xtick.color": SUB, "ytick.color": SUB, "axes.spines.top": False,
                     "axes.spines.right": False})


def main() -> None:
    CH.mkdir(exist_ok=True)
    d = pd.read_csv(OUT / "08_deposit_shocks.csv")
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    peak = d.banks_down_10pct_plus.idxmax()
    colors = [BLUE if i == peak else GRAY for i in d.index]
    bars = ax.bar(d.quarter, d.banks_down_10pct_plus, color=colors, width=0.7)
    b = bars[peak]
    ax.annotate(f"{d.quarter[peak]}: {d.banks_down_10pct_plus[peak]} banks", (b.get_x() + b.get_width() / 2, b.get_height()),
                ha="center", va="bottom", fontsize=10, color=TEXT, xytext=(0, 3), textcoords="offset points")
    ax.set_xticks(range(0, len(d), 4)); ax.set_xticklabels(d.quarter[::4])
    ax.set_ylim(0, 23); ax.set_ylabel("Banks losing 10%+ of deposits")
    ax.set_title("Deposit runs peaked in the SVB quarter", loc="left", color=TEXT, fontsize=12)
    ax.yaxis.grid(True, color="#eeeeee"); ax.set_axisbelow(True)
    fig.tight_layout(); fig.savefig(CH / "deposit_shocks.png", dpi=160); plt.close(fig)

    n = pd.read_csv(OUT / "05_nim_cycle.csv")
    tiers = [t.split(". ", 1)[1].replace("$", r"\$") for t in n.size_tier]
    fig, ax = plt.subplots(figsize=(7, 3.6))
    x = range(len(n)); w = 0.26
    for k, (col, lab, c) in enumerate([("nim_2021q4", "2021 Q4", "#c6dcf7"), ("nim_2023q4", "2023 Q4", "#7aaeee"), ("nim_2026q2", "2026 Q2", BLUE)]):
        ax.bar([i + (k - 1) * w for i in x], n[col], width=w - 0.02, color=c, label=lab)
    ax.set_xticks(list(x)); ax.set_xticklabels(tiers)
    ax.set_ylabel("Median net interest margin (%)"); ax.set_ylim(0, 4.8)
    ax.set_title("Margins are higher today for every size tier", loc="left", color=TEXT, fontsize=12)
    ax.legend(frameon=False, ncol=3, loc="upper left", fontsize=9)
    ax.yaxis.grid(True, color="#eeeeee"); ax.set_axisbelow(True)
    fig.tight_layout(); fig.savefig(CH / "nim_by_size.png", dpi=160); plt.close(fig)


if __name__ == "__main__":
    main()
