# step5_keeper_guess.py
# Part 2 of the analysis (World Cup shootouts): the guessing game with the keeper.
# Saves two charts into figs/ and prints the numbers behind them.
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from scipy.stats import fisher_exact

from common import (BLUE, GRID, INK, INK2, ORANGE, SURF, WORLDCUP_CSV, clean_axes,
                    pct_axis, save, summarise)

pd.set_option("display.precision", 3)
pd.set_option("display.width", 120)

wc = pd.read_csv(WORLDCUP_CSV)
gr = wc.guessed_right
print(f"{len(wc)} World Cup shootout kicks, goal rate {wc.is_goal.mean():.1%}")
print(f"Keeper guessed right: {gr.mean():.1%} of kicks")
print(f"  goal rate when right: {wc[gr].is_goal.mean():.1%}   when wrong: {wc[~gr].is_goal.mean():.1%}")
wrong = wc[~gr]
print(f"  failures after a wrong guess: {wrong.saved.sum()} saves, {(~wrong.on_target).sum()} misses\n")


# ================================================================ 1. kick direction x keeper dive grid
order = ["Left", "Centre", "Right"]
grid_n = pd.crosstab(wc.dive, wc.side).reindex(index=order, columns=order, fill_value=0)
grid_rate = pd.crosstab(wc.dive, wc.side, values=wc.is_goal, aggfunc="mean") \
              .reindex(index=order, columns=order)
print("Number of kicks (rows = keeper dive, columns = kick direction):")
print(grid_n.to_string())
print("\nGoal rate:")
print(grid_rate.round(2).to_string(), "\n")

cmap = plt.get_cmap("Blues")
fig, ax = plt.subplots(figsize=(8.2, 6.4))
for i, dive in enumerate(order):
    for j, kick in enumerate(order):
        n, rate = grid_n.loc[dive, kick], grid_rate.loc[dive, kick]
        x0, y0 = j, 2 - i
        if n < 10:   # too few kicks to colour meaningfully
            ax.add_patch(Rectangle((x0 + .03, y0 + .03), .94, .94, color="#efeeea", lw=0))
            ax.text(x0 + .5, y0 + .56, f"{rate:.0%}" if n else "–", ha="center", va="center",
                    fontsize=15, color=INK2)
            ax.text(x0 + .5, y0 + .3, f"n={n} · too few", ha="center", fontsize=9, color=INK2)
        else:
            shade = np.clip((rate - .4) / .6, 0, 1)   # 40% = lightest, 100% = darkest
            ax.add_patch(Rectangle((x0 + .03, y0 + .03), .94, .94,
                                   color=cmap(.2 + .65 * shade), lw=0))
            tc = "white" if shade > .55 else INK
            ax.text(x0 + .5, y0 + .56, f"{rate:.0%}", ha="center", va="center", fontsize=20,
                    fontweight="bold", color=tc)
            ax.text(x0 + .5, y0 + .3, f"n={n}", ha="center", fontsize=10, color=tc)
        if dive == kick:   # keeper went the same way as the ball
            ax.add_patch(Rectangle((x0 + .03, y0 + .03), .94, .94, fill=False, ec=ORANGE, lw=3))
ax.set_xlim(0, 3)
ax.set_ylim(0, 3)
ax.set_xticks([.5, 1.5, 2.5], order, fontsize=11)
ax.set_yticks([2.5, 1.5, .5], ["Left", "Stayed\ncentre", "Right"], fontsize=11)
clean_axes(ax, keep=())
ax.set_xlabel("Where the kicker aimed (kicker's view)", fontsize=11, labelpad=8)
ax.set_ylabel("Where the keeper dived", fontsize=11, labelpad=8)
ax.set_title("Goal rate for every kicker–keeper combination", loc="left", fontsize=15,
             fontweight="bold", pad=34)
ax.text(0, 3.08, f"Orange outline = keeper guessed right ({gr.mean():.0%} of kicks). "
        f"Right guess: {wc[gr].is_goal.mean():.0%} scored · wrong guess: "
        f"{wc[~gr].is_goal.mean():.0%}.", fontsize=9.5, color=INK2)
fig.text(.01, .005, f"{len(wc)} kicks from every World Cup shootout, 1982–2018. "
         "Data: Kaggle (hand-logged).", fontsize=8, color=INK2)
save(fig, "05_kicker_vs_keeper_grid")


# ================================================================ 2. height vs a correct guess
lr = wc[wc.side != "Centre"].copy()   # left/right kicks only, where a guess means something
lr["guess"] = np.where(lr.guessed_right, "Keeper guessed right", "Keeper guessed wrong")
hg = summarise(lr, ["height", "guess"])
print("Goal rate by height and keeper guess (left/right kicks):")
print(hg.to_string(index=False))
right = lr[lr.guessed_right]
p = fisher_exact(pd.crosstab(right.height == "High", right.is_goal).values)[1]
print(f"Keeper guessed right, high vs lower shots, Fisher's exact test: p = {p:.4f}")
print(f"On-target rate by height: {wc.groupby('height').on_target.mean().round(2).to_dict()}\n")

colours = {"Keeper guessed right": ORANGE, "Keeper guessed wrong": BLUE}
offsets = {"Keeper guessed right": -.14, "Keeper guessed wrong": .14}
heights = ["High", "Mid", "Low"]
fig, ax = plt.subplots(figsize=(9, 4.4))
for _, r in hg.iterrows():
    y = heights.index(r.height) + offsets[r.guess]
    ax.plot([r.ci_low, r.ci_high], [y, y], color=colours[r.guess], lw=2.5, solid_capstyle="round")
    ax.scatter(r.rate, y, s=80, color=colours[r.guess], edgecolor=SURF, linewidth=2, zorder=3)
    ax.text(r.ci_high + .015, y, f"{r.rate:.0%}  (n={r.n})", va="center", fontsize=9.5,
            color=INK2)
for label, c in colours.items():
    ax.scatter([], [], color=c, s=60, label=label)
ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, frameon=False, fontsize=10)
ax.set_yticks([0, 1, 2], heights, fontsize=11)
ax.set_ylim(2.5, -.5)
ax.set_xlim(0.2, 1.12)
pct_axis(ax)
ax.grid(axis="x", color=GRID, lw=.8)
ax.set_axisbelow(True)
clean_axes(ax)
ax.set_title("A correct guess stops low shots, not high ones", loc="left", fontsize=15,
             fontweight="bold", pad=30)
fig.text(.01, -.04, "Goal rate by shot height, left/right kicks only. Lines: 95% confidence "
         "intervals. Data: World Cup shootouts 1982–2018.", fontsize=8, color=INK2)
save(fig, "06_height_vs_guess")


# ================================================================ 3. pressure (table only)
print("Decisive kicks (score to win / miss to lose) vs the rest:")
print(summarise(wc, "kick_type").to_string(index=False))
p = fisher_exact(pd.crosstab(wc.kick_type, wc.is_goal).values)[1]
print(f"Fisher's exact test: p = {p:.2f}")
wc["round"] = pd.cut(wc.Penalty_Number, [0, 4, 8, 12], labels=["Kicks 1-4", "Kicks 5-8", "Kicks 9+"])
print("\nGoal rate by kick order:")
print(summarise(wc, "round").to_string(index=False))