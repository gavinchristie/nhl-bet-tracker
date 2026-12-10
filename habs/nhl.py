import unicodedata

from . import config
import requests
from datetime import datetime
from zoneinfo import ZoneInfo

import json

BASE = "https://api-web.nhle.com/v1"

def get_game_state(game_id):
  r = requests.get(f"{BASE}/gamecenter/{game_id}/landing", timeout=10)
  r.raise_for_status()
  return r.json()


def get_reg_schedule(team="MTL"):
  team.upper()
  r = requests.get(f"{BASE}/club-schedule-season/{team}/now", timeout=10)
  r.raise_for_status()

  return [g for g in r.json()["games"] if g["gameType"] == 2]


def get_past_games(team="MTL"):
  all_games = get_reg_schedule(team)

  return [g for g in all_games
              if g["gameState"] in ("OFF")]


def get_future_games(team="MTL"):
  all_games = get_reg_schedule(team)

  return [g for g in all_games
              if g["gameState"] in ("FUT", "PRE")]


def last_game(team="MTR"):
  prev = get_past_games(team)
  return max(prev, key=lambda g: g["startTimeUTC"], default=None)


def next_game(team="MTL"):
  upcoming = get_future_games(team)  
  return min(upcoming, key=lambda g: g["startTimeUTC"], default=None)

def print_prev_game_wo_goals(game):
  awayTeam = print_team(game["awayTeam"])
  homeTeam = print_team(game["homeTeam"])
  lastPeriodType = "" if game["gameOutcome"]["lastPeriodType"] == "REG" else f" ({game["gameOutcome"]["lastPeriodType"]})"

  return f"{awayTeam} @ {homeTeam}: {game["awayTeam"]["score"]}-{game["homeTeam"]["score"]}{lastPeriodType}"


def print_prev_game(game):
  ret_str = print_prev_game_wo_goals(game) + "\n"
  goals = get_goals(game["id"])

  for g in goals:
    ret_str += f"{print_goal(g)}\n"

  return ret_str


def print_goal(g):
  strength = "" if g["strength"] == "ev" else f" ({g["strength"].upper()})"
  ret_str = f"{g["teamAbbrev"]["default"]}{strength}: {g["firstName"]["default"]} {g["lastName"]["default"]} ({g["goalsToDate"]})"
  last_a = len(g["assists"]) - 1
  if last_a > -1:
    ret_str += "\n\t"
    for i, a in enumerate(g["assists"]):
      has_next = i < last_a
      ret_str += f"{print_assists(a)}"
      if has_next:
        ret_str += ", "

  return ret_str


def print_assists(a):
  return f"{a["firstName"]["default"]} {a["lastName"]["default"]} ({a["assistsToDate"]})"


def get_goals(game_id):
  r = requests.get(f"{BASE}/gamecenter/{game_id}/landing", timeout=10)
  r.raise_for_status()
  d = r.json()
  goals = []
  for period in d.get("summary", {}).get("scoring", []):
    for goal in period.get("goals", []):
      goals.append(goal)

  return goals


def print_next_game(game):
  awayTeam = print_team(game["awayTeam"])
  homeTeam = print_team(game["homeTeam"])
  time = print_time(game["startTimeUTC"], config.TIMEZONE)

  return f"{awayTeam} @ {homeTeam}, {time}"


def get_common_name(game, team):
  if game["awayTeam"]["abbrev"] == team:
    return print_common_name(game["awayTeam"])
  else:
    return print_common_name(game["homeTeam"])
    

def print_common_name(team):
  return f"{team["placeName"]["default"]} {team["commonName"]["default"]}"


def print_team(team):
  if (team["commonName"]["default"] == "Canadiens"):
    return f"{team["commonName"]["default"]} {team["placeNameWithPreposition"]["fr"]}"
  else:
    return f"{team["placeName"]["default"]} {team["commonName"]["default"]}"


def print_time(utc, place):
  dt = datetime.fromisoformat(utc.replace("Z", "+00:00"))
  local = dt.astimezone(ZoneInfo(place))

  return local.strftime("%Y-%m-%d %H:%M")


def determine_result(awayTeam, homeTeam):
  winner = awayTeam["abbrev"] if awayTeam["score"] > homeTeam["score"] else homeTeam["abbrev"]

  return "W" if winner == config.TEAM else "L"


def determine_if_team(team):
  return True if team["abbrev"] == config.TEAM else False


def compare_team_names(a, b):
  return unicodedata.normalize("NFKD", a).encode("ascii", "ignore").decode().lower() == unicodedata.normalize("NFKD", b).encode("ascii", "ignore").decode().lower()


def profit(stake, odds, result):
  return stake * (odds - 1) if result == 'W' else -stake
