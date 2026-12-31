import logging

from habs import config, helpers, log, nhl, notify, odds, storage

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
  if nhl.determine_if_game_today(next_game):
    notify.notify_discord(
      f"HABS GAME TONIGHT!!!\n\n{nhl.print_next_game(next_game)}"
    )

    game_id = str(next_game["id"])

    helpers.sleep_till_game_start(next_game)

    # get and store the odds before the game
    game_odds = odds.get_odds(team_name)

    helpers.store_pregame_info(next_game, game_odds)

    notify.notify_discord(
      f"{nhl.print_team(next_game['awayTeam'])} ({game_odds['away']}) @ {nhl.print_team(next_game['homeTeam'])} ({game_odds['home']}) Starting Soon"
    )

    game_data = helpers.sleep_till_after_game(next_game, game_id)

    results_saved = helpers.store_post_game(game_data)

    if results_saved is None:
      notify.notify_discord(
        f"Couldn't pull game data from {storage.get_path()!s} for {game_id}: {nhl.print_next_game(next_game)}"
      )
    else:
      notify.notify_discord(
        f"{nhl.print_prev_game(game_data)}\n\nProfit: {nhl.profit(1, results_saved['home_odds'] if nhl.determine_if_team(game_data['homeTeam']) else results_saved['away_odds'], results_saved['result'])}"
      )


if __name__ == "__main__":
  try:
    main()
  except Exception:
    logger.exception("fatal")
    raise
