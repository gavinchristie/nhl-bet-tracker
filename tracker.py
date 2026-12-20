from habs import config
from habs import log
from habs import nhl
from habs import notify
from habs import storage
from habs import odds

import time
from datetime import date
from datetime import datetime
from zoneinfo import ZoneInfo

import logging
logger = logging.getLogger(__name__)

# 2026020379,2026-11-30T21:30:00Z,MTL,UTA,1.77,2.12,,,

def main():
  # setup, runs everytime
  storage.init_csv(config.TEAM, config.SEASON)
  log.setup()

  # Get the next game in the schedule
  next_game = nhl.next_game(config.TEAM)
  team_name = nhl.get_common_name(next_game, config.TEAM)

  # check if the next game is today
  if next_game["gameDate"] == date.today().isoformat():
    notify.notify_discord(f"HABS GAME TONIGHT!!!\n\n{nhl.print_next_game(next_game)}")

    game_id = str(next_game["id"])

    # wait until 1 hour before game start
    dt = datetime.fromisoformat(next_game["startTimeUTC"].replace("Z", "+00:00"))
    local = dt.astimezone(ZoneInfo(config.TIMEZONE)).timestamp()
    wait = local - (60 * 15) - time.time() # Check 15 minutes before game start

    if wait > 0:
      time.sleep(wait)

    # get and store the odds before the game
    game_odds = odds.get_odds(team_name)

    stored_games = storage.load_rows()
    stored_games[str(next_game["id"])] = {
      "game_id": str(next_game["id"]),
      "date": str(next_game["startTimeUTC"]),
      "away": next_game["awayTeam"]["abbrev"],
      "home": next_game["homeTeam"]["abbrev"],
      "away_odds": str(game_odds["away"]),
      "home_odds": str(game_odds["home"]),
      "away_score": "",
      "home_score": "",
      "result": "",
    }

    notify.notify_discord(f"{nhl.print_team(next_game["awayTeam"])} ({game_odds["away"]}) @ {nhl.print_team(next_game["homeTeam"])} ({game_odds["home"]}) Starting Soon")

    storage.save_rows(stored_games)

    dt = datetime.fromisoformat(next_game["startTimeUTC"].replace("Z", "+00:00"))
    end = dt.astimezone(ZoneInfo(config.TIMEZONE)).timestamp() + (5 * 3600)
    if end - time.time() > 0:
      time.sleep(3600 * 4)

    game_done = False
    game_data = {}
    sleep_time = 0

    # check if game is done, if not wait 1/2 hour for up to 4 hours
    while sleep_time < (3600 * 4):
      game_data = nhl.get_game_state(game_id)
      if game_data["gameState"] in ("FINAL", "OFF"):
        break
      sleep_time += 1800
      time.sleep(1800)

    # store the final results of the game and send notify to discord
    stored_games = storage.load_rows()

    if game_id in stored_games:
      stored_games[game_id]["away_score"] = str(game_data["awayTeam"]["score"])
      stored_games[game_id]["home_score"] = str(game_data["homeTeam"]["score"])
      stored_games[game_id]["result"] = nhl.determine_result(game_data["awayTeam"], game_data["homeTeam"])

      storage.save_rows(stored_games)
      notify.notify_discord(f"nhl.print_prev_game(game_data)\n\nProfit: {nhl.profit(1, stored_games[game_id]["home_odds"] if nhl.determine_if_team(game_data["homeTeam"]) else stored_games[game_id]["away_odds"])}")
    else:
      notify.notify_discord(f"Couldn't pull game data from {str(storage.get_path())} for {game_id}: {nhl.print_next_game(next_game)}")

  return


if __name__ == "__main__":
  try:
    main()
  except Exception:
    logger.exception("fatal")
    raise