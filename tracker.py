from habs import config
from habs import log
from habs import nhl
from habs import notify
from habs import storage

import logging
logger = logging.getLogger(__name__)

def main():
  # setup, runs everytime
  storage.init_csv(config.TEAM, config.SEASON)
  log.setup()

  # get next game
  # check if game is today
  # if yes send message to discord and sleep until 1 hour before
    # fetch game odds
    # write odds to file
    # send game info to discord
    # sleep for 4 hours
    # if game is done
      # check score and write to file
      # send message to discord
    # if not sleep again for 1 hour
    # if it's longer than 6 hours close program

  game = nhl.last_game(config.TEAM)
  next_game = nhl.next_game(config.TEAM)

  print(nhl.print_prev_game(game))
  print(nhl.print_next_game(next_game))

  notify.notify_discord(nhl.print_next_game(next_game))

  return


if __name__ == "__main__":
  try:
    main()
  except Exception:
    logger.exception("fatal")
    raise