from pathlib import Path

_path = None

def init_csv(team, season):
  global _path
  _path = Path(f"data/{team}_{season}.csv")
  _path.parent.mkdir(parents=True, exist_ok=True)
  if not _path.exists():
    with open(_path, "a") as f:
      f.write("odds,score,win/lose")
