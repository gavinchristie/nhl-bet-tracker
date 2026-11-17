from . import config
import requests
from datetime import datetime
from zoneinfo import ZoneInfo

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


def print_game(game):
  awayTeam = print_team(game["awayTeam"])
  homeTeam = print_team(game["homeTeam"])
  time = print_time(game["startTimeUTC"], config.TIMEZONE)

  return f"{awayTeam} @ {homeTeam}, {time}"


def print_team(team):
  if (team["commonName"]["default"] == "Canadiens"):
    return f"{team["commonName"]["default"]} {team["placeNameWithPreposition"]["fr"]}"
  else:
    return f"{team["placeName"]["default"]} {team["commonName"]["default"]}"


def print_time(utc, place):
  dt = datetime.fromisoformat(utc.replace("Z", "+00:00"))
  local = dt.astimezone(ZoneInfo(place))

  return local.strftime("%Y-%m-%d %H:%M")
