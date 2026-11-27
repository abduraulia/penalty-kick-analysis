# step1_pull_statsbomb.py
# Downloads every penalty from StatsBomb's free open data
# (https://github.com/statsbomb/open-data) and saves them to data/raw/.
#
#   python step1_pull_statsbomb.py          full download (about 10 minutes)
#   python step1_pull_statsbomb.py --test   only the first 50 matches, to check it works
import json
import sys
import concurrent.futures as cf

import requests

from common import RAW, STATSBOMB_RAW

BASE = "https://raw.githubusercontent.com/statsbomb/open-data/master/data/"
TEST = "--test" in sys.argv
session = requests.Session()


def list_matches():
    """Every match in every competition-season StatsBomb has released."""
    matches = []
    for comp in session.get(BASE + "competitions.json", timeout=60).json():
        url = BASE + f"matches/{comp['competition_id']}/{comp['season_id']}.json"
        r = session.get(url, timeout=60)
        if r.status_code != 200:
            continue
        for m in r.json():
            matches.append({
                "match_id": m["match_id"],
                "competition": comp["competition_name"],
                "season": comp["season_name"],
                "gender": comp["competition_gender"],
                "date": m["match_date"],
                "home": m["home_team"]["home_team_name"],
                "away": m["away_team"]["away_team_name"],
                "stage": m.get("competition_stage", {}).get("name"),
            })
    return matches


def penalties_in(match):
    """Download one match's events; keep penalty shots plus the keeper's event after each."""
    for _ in range(3):  # retry a couple of times on network hiccups
        try:
            url = BASE + f"events/{match['match_id']}.json"
            events = session.get(url, timeout=60).json()
            break
        except Exception:
            continue
    else:
        return match["match_id"], None

    found = []
    for i, e in enumerate(events):
        if e["type"]["name"] == "Shot" and e["shot"]["type"]["name"] == "Penalty":
            keeper = next((f for f in events[i + 1:i + 6]
                           if f["type"]["name"] == "Goal Keeper"), None)
            found.append({"match": match, "shot": e, "gk": keeper})
    return match["match_id"], found


if __name__ == "__main__":
    matches = list_matches()
    print(f"Found {len(matches):,} matches")
    if TEST:
        matches = matches[:50]
        print("Test mode: only downloading the first 50")

    penalties, failed = [], []
    with cf.ThreadPoolExecutor(max_workers=16) as pool:
        for k, (match_id, found) in enumerate(pool.map(penalties_in, matches), 1):
            if found is None:
                failed.append(match_id)
            else:
                penalties.extend(found)
            if k % 250 == 0:
                print(f"  {k:,}/{len(matches):,} matches, {len(penalties):,} penalties so far")

    RAW.mkdir(parents=True, exist_ok=True)
    with open(STATSBOMB_RAW, "w") as f:
        json.dump(penalties, f)
    print(f"Saved {len(penalties):,} penalties to {STATSBOMB_RAW.name}")
    print(f"{len(failed)} matches failed to download: {failed[:10]}")