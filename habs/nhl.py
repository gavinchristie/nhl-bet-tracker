import unicodedata
import time

from . import config
import requests
from datetime import datetime
from zoneinfo import ZoneInfo

import logging
logger = logging.getLogger(__name__)

BASE = "https://api-web.nhle.com/v1"
RETRY_STATUSES = {429, 500, 502, 503, 504}

def get_json(url, retries=3, **kwargs):
  for attempt in range(retries):
    wait = 30 * (attempt + 1)
    try:
      r = requests.get(url, timeout=10, **kwargs)
    except:
      logger.warning("request to %s failed, attempt %d", url, attempt + 1)
    else:
      if r.status_code not in RETRY_STATUSES:
        r.raise_for_status() # if it doesn't make sense to retry, immediately raise status
        return r.json()
      wait = int(r.headers.get("Retry-After", wait))
      logger.warning("%s from %s, attempt %d", r.status_code, url, attempt + 1)
      if attempt < retries - 1:
        time.sleep(wait)
  raise requests.RequestException(f"gave up after {retries} tries: {url}")


def get_game_state(game_id):
  return get_json(f"{BASE}/gamecenter/{game_id}/landing")


def get_reg_schedule(team="MTL"):
  team.upper()
  r = get_json(f"{BASE}/club-schedule-season/{team}/now")

  return [g for g in r["games"] if g["gameType"] == 2]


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


def get_common_name(game, team):
  if game["awayTeam"]["abbrev"] == team:
    return print_common_name(game["awayTeam"])
  else:
    return print_common_name(game["homeTeam"])


def determine_result(awayTeam, homeTeam):
  winner = awayTeam["abbrev"] if awayTeam["score"] > homeTeam["score"] else homeTeam["abbrev"]

  return "W" if winner == config.TEAM else "L"


def determine_if_team(team):
  return True if team["abbrev"] == config.TEAM else False


def compare_team_names(a, b):
  return unicodedata.normalize("NFKD", a).encode("ascii", "ignore").decode().lower() == unicodedata.normalize("NFKD", b).encode("ascii", "ignore").decode().lower()


def profit(stake, odds, result):
  return stake * (odds - 1) if result == 'W' else -stake


def get_goals(game_id):
  d = get_json(f"{BASE}/gamecenter/{game_id}/landing")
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


def print_common_name(team):
  return f"{team["placeName"]["default"]} {team["commonName"]["default"]}"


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


def print_team(team):
  if (team["commonName"]["default"] == "Canadiens"):
    return f"{team["commonName"]["default"]} {team["placeNameWithPreposition"]["fr"]}"
  else:
    return f"{team["placeName"]["default"]} {team["commonName"]["default"]}"


def print_time(utc, place):
  dt = datetime.fromisoformat(utc.replace("Z", "+00:00"))
  local = dt.astimezone(ZoneInfo(place))

  return local.strftime("%Y-%m-%d %H:%M")
