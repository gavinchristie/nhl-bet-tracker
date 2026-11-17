import requests

BASE = "https://api-web.nhle.com/v1"

def get_reg_schedule(team="MTL"):
  r = requests.get(f"{BASE}/club-schedule-season/{team}/now", timeout=10)
  r.raise_for_status()

  return [g for g in r.json()["games"] if g["gameType"] == 2]


def get_future_games(team="MTL"):
  all_games = get_reg_schedule(team)

  return [g for g in all_games
              if g["gameState"] in ("FUT", "PRE")]


def next_game(team="MTL"):
  upcoming = get_future_games(team)  
  return min(upcoming, key=lambda g: g["startTimeUTC"], default=None)
