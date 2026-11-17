from habs import config
from habs import storage
from habs import nhl

import json

def main():
  storage.init_csv(config.TEAM, config.SEASON)

  print(json.dumps(nhl.next_game(config.TEAM), indent=2))

  return


if __name__ == "__main__":
  main()