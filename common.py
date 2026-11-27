# common.py
# Shared paths, chart style and helper functions. Every step script imports this.
# Don't run this file directly.
from pathlib import Path

import matplotlib.pyplot as plt
from statsmodels.stats.proportion import proportion_confint

# ---------------------------------------------------------------- paths
ROOT = Path(__file__).parent
DATA = ROOT / "data"
RAW = DATA / "raw"
FIGS = ROOT / "figs"

STATSBOMB_RAW = RAW / "statsbomb_penalties_raw.json"
STATSBOMB_CSV = DATA / "statsbomb_penalties.csv"
WORLDCUP_RAW = RAW / "WorldCupShootouts.csv"
WORLDCUP_CSV = DATA / "worldcup_shootouts.csv"

# ---------------------------------------------------------------- goal geometry
# StatsBomb pitch is 120 x 80 yards, attacking towards x = 120.
# Posts at y = 36 and 44, crossbar 2.67 yards high.
# Looking from the penalty spot, y < 40 is the KICKER'S LEFT.
POST_L, POST_R, BAR = 36.0, 44.0, 2.67

# ---------------------------------------------------------------- chart style
INK, INK2, GRID, SURF = "#0b0b0b", "#52514e", "#d9d8d3", "#fcfcfb"
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "text.color": INK, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.edgecolor": GRID,
    "figure.facecolor": SURF, "axes.facecolor": SURF,
})


# ---------------------------------------------------------------- stats helpers
def rate_ci(successes, n):
    """Proportion with a 95% Wilson confidence interval: (rate, low, high)."""
    lo, hi = proportion_confint(successes, n, method="wilson")
    return successes / n, lo, hi


def summarise(df, by, col="is_goal"):
    """Rate of a True/False column (default: goals) for each group, with 95% CI."""
    g = df.groupby(by, observed=True)[col].agg(n="size", hits="sum").reset_index()
    ci = g.apply(lambda r: rate_ci(r.hits, r.n), axis=1, result_type="expand")
    g[["rate", "ci_low", "ci_high"]] = ci
    return g


# ---------------------------------------------------------------- chart helpers
def pct_axis(ax):
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))


def clean_axes(ax, keep=("bottom",)):
    """Hide chart borders except the ones in `keep`, and add a light vertical grid."""
    for side in ["top", "right", "left", "bottom"]:
        ax.spines[side].set_visible(side in keep)
    ax.tick_params(length=0)


def draw_goal(ax):
    """Draw the goal frame and ground line, viewed from the penalty spot."""
    ax.plot([POST_L, POST_L, POST_R, POST_R], [0, BAR, BAR, 0],
            color=INK, lw=3, solid_capstyle="round")
    ax.axhline(0, color=INK2, lw=1)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)


def save(fig, name):
    """Save a figure into figs/ as a PNG."""
    FIGS.mkdir(exist_ok=True)
    path = FIGS / f"{name}.png"
    fig.savefig(path, dpi=160, bbox_inches="tight", pad_inches=0.25)
    plt.close(fig)
    print(f"Saved {path.relative_to(ROOT)}")