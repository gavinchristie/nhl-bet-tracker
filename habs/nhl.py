import logging
import unicodedata
from datetime import date, datetime
from zoneinfo import ZoneInfo

from . import config, fetcher

logger = logging.getLogger(__name__)

BASE = "https://api-web.nhle.com/v1"


class GameFetchError(Exception):
  pass


def get_game_state(game_id):
  return fetcher.get_json(f"{BASE}/gamecenter/{game_id}/landing")


def get_reg_schedule(team="MTL"):
  team = team.upper()
  r = fetcher.get_json(f"{BASE}/club-schedule-season/{team}/now")

  return [g for g in r["games"] if g["gameType"] == 2]


def get_past_games(team="MTL"):
  all_games = get_reg_schedule(team)

  return [g for g in all_games
              if g["gameState"] in ("OFF")]


def get_future_games(team="MTL"):
  all_games = get_reg_schedule(team)

  return [g for g in all_games
              if g["gameState"] in ("FUT", "PRE")]


def last_game(team="MTL"):
  prev = get_past_games(team)
  return max(prev, key=lambda g: g["startTimeUTC"], default=None)


def next_game(team="MTL"):
  upcoming = get_future_games(team)
  if not upcoming:
    raise GameFetchError(f"no upcoming games for {team}")

  return min(upcoming, key=lambda g: g["startTimeUTC"])


def get_common_name(game, team):
  if game["awayTeam"]["abbrev"] == team:
    return print_common_name(game["awayTeam"])
  else:
    return print_common_name(game["homeTeam"])


def determine_result(awayTeam, homeTeam):
  winner = awayTeam["abbrev"] if awayTeam["score"] > homeTeam["score"] else homeTeam["abbrev"]

  return "W" if winner == config.TEAM else "L"


def determine_if_team(team):
  return team["abbrev"] == config.TEAM


def determine_if_game_today(next_game):
  return next_game["gameDate"] == date.today().isoformat()


def compare_team_names(a, b):
  return unicodedata.normalize("NFKD", a).encode("ascii", "ignore").decode().lower() == unicodedata.normalize("NFKD", b).encode("ascii", "ignore").decode().lower()


def profit(stake, odds, result):
  return stake * (odds - 1) if result == 'W' else -stake


def get_goals(game_id):
  d = fetcher.get_json(f"{BASE}/gamecenter/{game_id}/landing")
  goals = []
  for period in d.get("summary", {}).get("scoring", []):
    goals.extend(period.get("goals", []))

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
  dt = datetime.fromisoformat(utc)
  local = dt.astimezone(ZoneInfo(place))

  return local.strftime("%Y-%m-%d %H:%M")
