from habs import config
from habs import storage

def main():
  storage.init_csv(config.TEAM, config.SEASON)
  return


if __name__ == "__main__":
  main()