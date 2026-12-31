import csv
from pathlib import Path

_path = None

FIELDS = [
  "game_id",
  "date",
  "away",
  "home",
  "away_odds",
  "home_odds",
  "away_score",
  "home_score",
  "result",
]


def init_csv(team, season):
  global _path
  _path = Path(f"data/{team}_{season}.csv")
  _path.parent.mkdir(parents=True, exist_ok=True)
  if not _path.exists():
    with open(_path, "a") as f:
      f.write(
        "game_id,date,away,home,away_odds,home_odds,away_score,home_score,result"
      )


def load_rows():
  if not _path.exists():
    return {}
  with open(_path, newline="") as f:
    return {row["game_id"]: row for row in csv.DictReader(f)}


def save_rows(rows):
  ordered = sorted(rows.values(), key=lambda r: r["date"])

  with open(_path, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=FIELDS)
    w.writeheader()
    w.writerows(ordered)


def get_path():
  return _path
