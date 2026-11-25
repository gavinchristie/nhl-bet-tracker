from habs import config
from habs import storage
from habs import nhl


def main():
  storage.init_csv(config.TEAM, config.SEASON)

  played_games = nhl.get_past_games(config.TEAM)
  stored_games = storage.load_rows()

  for g in played_games:
    if str(g["id"]) not in stored_games:
      stored_games[str(g["id"])] = {
        "game_id": str(g["id"]),
        "date": str(g["startTimeUTC"]),
        "away": g["awayTeam"]["abbrev"],
        "home": g["homeTeam"]["abbrev"],
        "away_odds": "",
        "home_odds": "",
        "away_score": str(g["awayTeam"]["score"]),
        "home_score": str(g["homeTeam"]["score"]),
        "result": nhl.determine_result(g["awayTeam"], g["homeTeam"]),
      }

  storage.save_rows(stored_games)

  return


if __name__ == "__main__":
  main()
