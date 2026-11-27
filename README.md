# Where Should You Shoot a Penalty?

An analysis of **1,481 professional penalties** (StatsBomb open data) and **279 World Cup shootout kicks** (1982–2018), looking at where penalties score and how the guessing game between kicker and keeper plays out.

![Goal rate by zone](figs/02_zone_heatmap.png)

## Key findings

- **Top corners convert best (80%)**, even counting shots that fly over the bar. Low and mid shots to the kicker's left are the most common choice and among the least successful (68–72%).
- **Height is a trade-off.** Only 77% of high penalties hit the target (vs 95%+ for low and mid), but 99% of high shots that are on target go in.
- **A correct guess stops low shots, not high ones.** When the keeper dives the right way, low shots score 45% but high shots still score 81% (p = 0.004).
- **Shootouts convert less than normal play** (67% vs 76%, p < 0.001). The gap comes mainly from kickers missing the target (12% vs 5.5%), not from more saves (22% vs 18%).
- **The "natural side" doesn't matter.** Kickers favour it, but score equally well either way (74% vs 73%), as game theory predicts.
- **Decisive shootout kicks** (score to win, or miss to lose) show no clear difference (67% vs 70%, p = 0.70).

![Height vs keeper guess](figs/06_height_vs_guess.png)

## Project structure

```
penalty_project/
├── common.py                  shared paths, chart style, helper functions
├── step1_pull_statsbomb.py    downloads every penalty from StatsBomb open data
├── step2_clean_statsbomb.py   one tidy row per penalty -> data/statsbomb_penalties.csv
├── step3_where_to_shoot.py    Part 1 analysis: charts 01–04
├── step4_clean_worldcup.py    cleans the World Cup data -> data/worldcup_shootouts.csv
├── step5_keeper_guess.py      Part 2 analysis: charts 05–06
├── data/                      cleaned datasets (raw World Cup file in data/raw/)
└── figs/                      all charts
```

## Data

| Dataset | What it adds | Source |
|---|---|---|
| StatsBomb open data | Exact ball location incl. height; shootouts vs normal play | [github.com/statsbomb/open-data](https://github.com/statsbomb/open-data) |
| World Cup Penalty Shootouts | Keeper dive direction + 9-zone placement | [Kaggle](https://www.kaggle.com/datasets/pablollanderos33/world-cup-penalty-shootouts) |

StatsBomb data is used under their open data terms; credit StatsBomb if you reuse it.

## How to run

Requires Python 3.12.

```
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

python step1_pull_statsbomb.py
python step2_clean_statsbomb.py
python step3_where_to_shoot.py
python step4_clean_worldcup.py
python step5_keeper_guess.py
```

The cleaned CSVs are included, so steps 3 and 5 also run without re-downloading.

## Limitations

- The two datasets are separate samples and can't be joined; each answers its own question.
- The World Cup sample is small (279 kicks), so its confidence intervals are wide.
- The World Cup data was logged by hand from video.
- These are associations, not causes: kickers who go high may simply be better penalty takers.
- Shootouts differ from normal play in more than pressure (tournament settings, non-specialist takers).