from . import config
from . import nhl
import requests

BASE_URL = "https://api.the-odds-api.com/v4/sports/"
SPORT = "icehockey_nhl"
ENDPOINT = "odds"
MARKETS = "h2h" # Head to head odds
ODDS_FORMAT = "decimal" # don't want no American shit


def fetch_todays_odds():
  url = f"{BASE_URL}/{SPORT}/{ENDPOINT}"
  r = requests.get(
    url,
    params={
      "apiKey": config.ODDS_API_KEY,
      "region": config.REGION,
      "bookmakers": config.BOOKMAKERS,
      "oddsFormat": ODDS_FORMAT,
      "markets": MARKETS,
    },
    timeout=10
  )
  r.raise_for_status()
  return r.json()


def get_odds(team="Montreal Canadiens"):
  games = fetch_todays_odds()
  for g in games:
    if nhl.compare_team_names(g["away_team"], team) or nhl.compare_team_names(g["home_team"], team):
      for b in g["bookmakers"]:
        if b["key"] == config.BOOKMAKERS:
          for m in b["markets"]:
            if m["key"] == MARKETS:
              stuff = {"home": 1, "away": 1}
              for o in m["outcomes"]:
                if g["home_team"] == o["name"]:
                  stuff["home"] = o["price"]
                else:
                  stuff["away"] = o["price"]
              return stuff

  return None
