from habs import config
from habs import storage
from habs import nhl

import json

def main():
  storage.init_csv(config.TEAM, config.SEASON)

  game = nhl.next_game(config.TEAM)

  print(nhl.print_game(game))

  return


if __name__ == "__main__":
  main()