# step2_clean_statsbomb.py
# Turns the raw StatsBomb download into one tidy row per penalty:
# data/statsbomb_penalties.csv
import json

import numpy as np
import pandas as pd

from common import BAR, POST_L, POST_R, STATSBOMB_CSV, STATSBOMB_RAW

with open(STATSBOMB_RAW) as f:
    raw = json.load(f)

# ---------------------------------------------------------------- flatten
rows = []
for r in raw:
    m, s, gk = r["match"], r["shot"], r["gk"] or {}
    shot, keeper = s["shot"], gk.get("goalkeeper", {})
    end = shot.get("end_location", [np.nan] * 3) + [np.nan]  # some misses have no height
    rows.append({
        "match_id": m["match_id"], "competition": m["competition"], "season": m["season"],
        "gender": m["gender"], "date": m["date"], "stage": m["stage"],
        "home": m["home"], "away": m["away"],
        "period": s["period"], "minute": s["minute"],
        "shootout": s["period"] == 5,          # period 5 = penalty shootout
        "team": s["team"]["name"], "player": s["player"]["name"],
        "foot": shot["body_part"]["name"].replace(" Foot", ""),
        "outcome": shot["outcome"]["name"],
        "end_y": end[1], "end_z": end[2],      # where the ball ended up
        "keeper": gk.get("player", {}).get("name"),
        "keeper_action": keeper.get("technique", {}).get("name"),  # Diving / Standing
    })
df = pd.DataFrame(rows)

# ---------------------------------------------------------------- outcomes
df["is_goal"] = df.outcome == "Goal"
df["on_target"] = df.outcome.isin(["Goal", "Saved", "Saved to Post"])
df["saved"] = df.outcome.isin(["Saved", "Saved to Post"])
df["missed"] = ~df.on_target                   # off target, post, wayward

# ---------------------------------------------------------------- placement
# Split the goal into thirds across and up. Shots wide or over fall in the outer thirds.
w = (POST_R - POST_L) / 3
df["side"] = pd.cut(df.end_y, [-np.inf, POST_L + w, POST_R - w, np.inf],
                    labels=["Left", "Centre", "Right"])
df["height"] = pd.cut(df.end_z, [-np.inf, BAR / 3, 2 * BAR / 3, np.inf],
                      labels=["Low", "Mid", "High"])

# "Natural side": right-footers find it easier to hit across their body (to their left),
# left-footers to their right.
natural = np.where(df.foot == "Right", "Left", "Right")
df["placement_vs_foot"] = np.select(
    [df.side == "Centre", df.side.astype(str) == natural],
    ["Centre", "Natural side"], "Opposite side")
df.loc[df.side.isna(), "placement_vs_foot"] = np.nan

df = df.sort_values(["date", "match_id", "period", "minute"]).reset_index(drop=True)
df.to_csv(STATSBOMB_CSV, index=False)

# ---------------------------------------------------------------- quick check
print(f"{len(df):,} penalties from {df.match_id.nunique():,} matches")
print(f"{df.shootout.sum()} in shootouts, {(~df.shootout).sum()} in normal play")
print("\nOutcomes:")
print(df.outcome.value_counts().to_string())
print(f"\nGoal rate: {df.is_goal.mean():.1%}")
print(f"Missing height: {df.end_z.isna().sum()}")
print(f"Saved {STATSBOMB_CSV.name}")