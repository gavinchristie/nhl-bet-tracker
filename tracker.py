from habs import config
from habs import nhl
from habs import notify
from habs import storage


def main():
  storage.init_csv(config.TEAM, config.SEASON)

  game = nhl.last_game(config.TEAM)
  next_game = nhl.next_game(config.TEAM)

  print(nhl.print_prev_game(game))
  print(nhl.print_next_game(next_game))

  notify.notify_discord(nhl.print_next_game(next_game))

  return


if __name__ == "__main__":
  main()