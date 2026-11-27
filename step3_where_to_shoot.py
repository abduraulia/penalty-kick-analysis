# step3_where_to_shoot.py
# Part 1 of the analysis (StatsBomb): where do penalties go, and which work best?
# Saves four charts into figs/ and prints the numbers behind them.
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from scipy.stats import fisher_exact

from common import (AQUA, BAR, BLUE, GRID, INK, INK2, ORANGE, POST_L, POST_R, STATSBOMB_CSV,
                    SURF, clean_axes, draw_goal, pct_axis, save, summarise)

pd.set_option("display.precision", 3)
pd.set_option("display.width", 120)

sb = pd.read_csv(STATSBOMB_CSV)
sb["side"] = pd.Categorical(sb.side, ["Left", "Centre", "Right"])
sb["height"] = pd.Categorical(sb.height, ["High", "Mid", "Low"])
print(f"{len(sb):,} StatsBomb penalties, goal rate {sb.is_goal.mean():.1%}\n")


# ================================================================ 1. every penalty on the goal
cats = [("Goal", sb.is_goal, BLUE, "o"),
        ("Saved", sb.saved, ORANGE, "s"),
        ("Missed (off target / post)", sb.missed, AQUA, "^")]

fig, ax = plt.subplots(figsize=(10, 5.4))
draw_goal(ax)
for label, mask, colour, marker in cats:
    d = sb[mask & sb.end_z.notna()]
    ax.scatter(d.end_y, d.end_z.clip(upper=4.2), s=22, c=colour, marker=marker, alpha=.65,
               edgecolors=SURF, linewidths=.6, label=f"{label} ({mask.sum():,})")
ax.set_xlim(34, 46)
ax.set_ylim(-0.6, 4.4)
ax.text(POST_L, -0.4, "Kicker's left", color=INK2, fontsize=10)
ax.text(POST_R, -0.4, "Kicker's right", ha="right", color=INK2, fontsize=10)
ax.legend(loc="lower left", ncol=3, frameon=False, bbox_to_anchor=(0, 1.0), fontsize=10,
          handletextpad=.3, columnspacing=1.5)
ax.set_title(f"Where {len(sb):,} penalties ended up", loc="left", fontsize=15,
             fontweight="bold", pad=34)
fig.text(.01, .02, "Viewed from the penalty spot. Saved shots are plotted where the keeper "
         "stopped them; shots over the bar are capped at the top. Data: StatsBomb open data.",
         color=INK2, fontsize=8)
save(fig, "01_placement")


# ================================================================ 2. goal rate by zone
zones = summarise(sb.dropna(subset=["height"]), ["height", "side"])
print("Goal rate by zone:")
print(zones.to_string(index=False), "\n")

w, h = (POST_R - POST_L) / 3, BAR / 3
cmap = plt.get_cmap("Blues")
fig, ax = plt.subplots(figsize=(10, 4.6))
for _, z in zones.iterrows():
    i = ["High", "Mid", "Low"].index(z.height)
    j = ["Left", "Centre", "Right"].index(z.side)
    x0, y0 = POST_L + j * w, BAR - (i + 1) * h
    shade = np.clip((z.rate - .6) / .3, 0, 1)          # 60% = lightest, 90% = darkest
    ax.add_patch(Rectangle((x0 + .03, y0 + .03), w - .06, h - .06,
                           color=cmap(.15 + .7 * shade), lw=0))
    tc = "white" if shade > .55 else INK
    ax.text(x0 + w / 2, y0 + h * .58, f"{z.rate:.0%}", ha="center", va="center",
            fontsize=17, fontweight="bold", color=tc)
    ax.text(x0 + w / 2, y0 + h * .25, f"n={z.n}  ({z.ci_low:.0%}–{z.ci_high:.0%})",
            ha="center", va="center", fontsize=8.5, color=tc)
draw_goal(ax)
ax.set_xlim(34.8, 45.2)
ax.set_ylim(-0.2, 3.0)
ax.text(POST_L, -0.35, "Kicker's left", color=INK2, fontsize=10)
ax.text(POST_R, -0.35, "Kicker's right", ha="right", color=INK2, fontsize=10)
ax.set_title("Penalty conversion rate by where the shot was aimed", loc="left",
             fontsize=15, fontweight="bold")
fig.text(.01, .01, "Goals ÷ penalties aimed at that zone. Brackets: 95% confidence interval. "
         "'High' includes shots over the bar. Data: StatsBomb open data.", color=INK2, fontsize=8)
save(fig, "02_zone_heatmap")


# ================================================================ 3. height trade-off
hd = sb.dropna(subset=["height"])
on_target = summarise(hd, "height", "on_target")
scored_if_on = summarise(hd[hd.on_target], "height")
print("Chance of hitting the target, by height:")
print(on_target.to_string(index=False))
print("\nChance of scoring if on target, by height:")
print(scored_if_on.to_string(index=False))
print("\nOverall goal rate by height:")
print(summarise(hd, "height").to_string(index=False), "\n")

fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
order = ["High", "Mid", "Low"]
for ax, tbl, title in [(axes[0], on_target, "Chance of hitting the target"),
                       (axes[1], scored_if_on, "Chance of scoring if on target")]:
    t = tbl.set_index("height").loc[order]
    y = np.arange(len(order))
    ax.barh(y, t.rate, color=BLUE, height=.55)
    ax.errorbar(t.rate, y, xerr=[t.rate - t.ci_low, t.ci_high - t.rate],
                fmt="none", ecolor=INK2, lw=1.2, capsize=3)
    for yi, v in zip(y, t.rate):
        ax.text(.02, yi, f"{v:.0%}", va="center", color="white", fontsize=11, fontweight="bold")
    ax.set_yticks(y, order, fontsize=11)
    ax.set_xlim(0, 1.05)
    pct_axis(ax)
    ax.grid(axis="x", color=GRID, lw=.8)
    ax.set_axisbelow(True)
    clean_axes(ax)
    ax.set_title(title, loc="left", fontsize=11.5, fontweight="bold")
axes[0].invert_yaxis()   # the panels share a y-axis, so flip it once: High on top
fig.suptitle("High penalties rarely get saved, but they miss more", x=.01, ha="left",
             fontsize=15, fontweight="bold", y=1.06)
fig.text(.01, -.06, "Lines: 95% confidence intervals. Data: StatsBomb open data.",
         fontsize=8, color=INK2)
save(fig, "03_height_tradeoff")


# ================================================================ 4. shootouts vs normal play
sb["situation"] = np.where(sb.shootout, "Shootout", "Normal play")
sit = summarise(sb, "situation")
p = fisher_exact(pd.crosstab(sb.shootout, sb.is_goal).values)[1]
print("Goal rate, shootouts vs normal play:")
print(sit.to_string(index=False))
print(f"Fisher's exact test: p = {p:.4f}")
print("\nHow the failures happen (share of all penalties):")
print(sb.groupby("situation")[["on_target", "saved", "missed"]].mean().round(3).to_string(), "\n")

fig, ax = plt.subplots(figsize=(8.5, 2.6))
for i, r in sit.iterrows():
    colour = BLUE if r.situation == "Normal play" else ORANGE
    ax.plot([r.ci_low, r.ci_high], [i, i], color=colour, lw=2.5, solid_capstyle="round")
    ax.scatter(r.rate, i, s=90, color=colour, edgecolor=SURF, linewidth=2, zorder=3)
    ax.text(r.ci_high + .01, i, f"{r.rate:.0%}  (n={r.n:,})", va="center", fontsize=10,
            color=INK2)
ax.set_yticks(range(len(sit)), sit.situation, fontsize=11)
ax.set_ylim(-.6, len(sit) - .4)
ax.invert_yaxis()
ax.set_xlim(.55, 1)
pct_axis(ax)
ax.grid(axis="x", color=GRID, lw=.8)
ax.set_axisbelow(True)
clean_axes(ax)
ax.set_title("Penalties convert less often in shootouts", loc="left", fontsize=15,
             fontweight="bold")
fig.text(.01, -.12, "Dots: goal rate. Lines: 95% confidence intervals. Data: StatsBomb open data.",
         fontsize=8, color=INK2)
save(fig, "04_shootout_vs_normal")


# ================================================================ 5. natural side (table only)
print("Where kickers aim, by kicking foot (columns add to 100%):")
print(pd.crosstab(sb.side, sb.foot, normalize="columns").round(2).to_string())
print("\nGoal rate by natural vs opposite side:")
print(summarise(sb.dropna(subset=["placement_vs_foot"]), "placement_vs_foot").to_string(index=False))