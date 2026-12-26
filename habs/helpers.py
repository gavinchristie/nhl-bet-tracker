import time
from datetime import datetime
from zoneinfo import ZoneInfo

from . import config, nhl, storage


def sleep_till_game_start(game):
  wait = calculate_start_wait(game)

  if wait > 0:
    time.sleep(wait)


# Check 15 minutes before game start
def calculate_start_wait(game):
  dt = datetime.fromisoformat(game["startTimeUTC"])
  local = dt.astimezone(ZoneInfo(config.TIMEZONE)).timestamp()
  return local - (60 * 15) - time.time()


def sleep_till_after_game(game, game_id):
    end = calcuate_time_till_end_of_game(game)
    if end - time.time() > 0:
      time.sleep(3600 * 4)
    
    game_data = {}
    sleep_time = 0

    # check if game is done, if not wait 1/4 hour for up to 4 hours
    while sleep_time < (3600 * 4):
      game_data = nhl.get_game_state(game_id)
      if game_data["gameState"] in ("FINAL", "OFF"):
        break
      sleep_time += 900
      time.sleep(900)
    
    return game_data


def calcuate_time_till_end_of_game(game):
  dt = datetime.fromisoformat(game["startTimeUTC"])
  return dt.astimezone(ZoneInfo(config.TIMEZONE)).timestamp() + (5 * 3600)


def store_pregame_info(game, odds):
    stored_games = storage.load_rows()
    stored_games[str(game["id"])] = {
      "game_id": str(game["id"]),
      "date": str(game["startTimeUTC"]),
      "away": game["awayTeam"]["abbrev"],
      "home": game["homeTeam"]["abbrev"],
      "away_odds": str(odds["away"]),
      "home_odds": str(odds["home"]),
      "away_score": "",
      "home_score": "",
      "result": "",
    }
    storage.save_rows(stored_games)


def store_post_game(game_data):
    stored_games = storage.load_rows()
    game_id = game_data["id"]

    if game_id in stored_games:
      stored_games[game_id]["away_score"] = str(game_data["awayTeam"]["score"])
      stored_games[game_id]["home_score"] = str(game_data["homeTeam"]["score"])
      stored_games[game_id]["result"] = nhl.determine_result(game_data["awayTeam"], game_data["homeTeam"])

      storage.save_rows(stored_games)
      return {"home_odds": stored_games[game_id]["home_odds"],
              "away_odds": stored_games[game_id]["away_odds"],
              "result": stored_games[game_id]["result"],
      }
    
    return None
  