# step4_clean_worldcup.py
# Cleans the World Cup shootout file (Kaggle, every World Cup shootout 1982-2018)
# and checks which viewpoint its left/right labels use.
# Output: data/worldcup_shootouts.csv
import numpy as np
import pandas as pd

from common import WORLDCUP_CSV, WORLDCUP_RAW

raw = pd.read_csv(WORLDCUP_RAW, encoding="utf-8-sig")  # the file starts with a hidden BOM
print(f"Raw file: {len(raw)} rows, {raw.Game_id.nunique()} shootouts")

# ---------------------------------------------------------------- cleaning
# Rows with no zone are kicks that were never taken: the shootout was already decided.
blank = raw.Zone.isna()
print(f"Dropping {blank.sum()} untaken kicks (every field blank)")
wc = raw[~blank].copy()

# Small fixes: two keeper values are lowercase 'l', and Romania is coded two ways.
print(f"Keeper values before fixing: {wc.Keeper.value_counts().to_dict()}")
wc["Keeper"] = wc.Keeper.str.upper()
wc["Team"] = wc.Team.replace({"RUM": "ROM"})

# ---------------------------------------------------------------- new columns
# Zones 1-9 run left to right, top to bottom:  1 2 3 / 4 5 6 / 7 8 9
wc["Zone"] = wc.Zone.astype(int)
wc["side"] = wc.Zone.map(lambda z: ["Left", "Centre", "Right"][(z - 1) % 3])
wc["height"] = wc.Zone.map(lambda z: ["High", "Mid", "Low"][(z - 1) // 3])
wc["dive"] = wc.Keeper.map({"L": "Left", "C": "Centre", "R": "Right"})
wc["is_goal"] = wc.Goal.astype(bool)
wc["on_target"] = wc.OnTarget.astype(bool)
wc["saved"] = wc.on_target & ~wc.is_goal
wc["guessed_right"] = wc.side == wc.dive
wc["kick_type"] = np.where(wc.Elimination == 1, "Decisive kick", "Other kicks")

# ---------------------------------------------------------------- viewpoint check
# If the shot zone and the keeper's dive use the same left/right, saves should happen
# almost only when the labels match.
lr = wc[wc.side != "Centre"]
match = lr[lr.side == lr.dive]
opposite = lr[lr.side.map({"Left": "Right", "Right": "Left"}) == lr.dive]
print("\nViewpoint check (left/right kicks only):")
print(f"  labels match:    {len(match):3d} kicks, {match.saved.sum():2d} saves, "
      f"goal rate {match.is_goal.mean():.0%}")
print(f"  labels opposite: {len(opposite):3d} kicks, {opposite.saved.sum():2d} saves, "
      f"goal rate {opposite.is_goal.mean():.0%}")
right_footers = wc[wc.Foot == "R"].side.value_counts(normalize=True).round(2).to_dict()
print(f"  right-footers aim: {right_footers}  (mostly Left = kicker's natural side)")

wc.to_csv(WORLDCUP_CSV, index=False)
print(f"\nClean: {len(wc)} kicks, goal rate {wc.is_goal.mean():.1%}, "
      f"on target {wc.on_target.mean():.1%}")
print(f"Saved {WORLDCUP_CSV.name}")