import pytest

from habs import config, fetcher, odds


def make_game(outcomes):
  return {
    "home_team": "Montreal Canadiens",
    "away_team": "Toronto Maple Leafs",
    "bookmakers": [{"key": "bets",
                    "markets": [{"key": "h2h", "outcomes": outcomes}]}],
  }

def test_get_odds_no_games(monkeypatch):
  monkeypatch.setattr(odds, "fetch_todays_odds", list)
  team = "best team"

  with pytest.raises(odds.OddsFetchError, match=f"no {odds.MARKETS} odds from {config.BOOKMAKERS} for {team}"):
    odds.get_odds(team)

def test_correct_url(monkeypatch):
  urls = []
  parameters = []

  def fake_get_json(url, params):
    urls.append(url)
    parameters.append(params)
    return {"odds": []}
  
  monkeypatch.setattr(odds.fetcher, "get_json",  fake_get_json)
  
  odds.fetch_todays_odds()
  
  assert urls == [f"{odds.BASE_URL}/{odds.SPORT}/{odds.ENDPOINT}"]
  assert parameters == [{"apiKey": config.ODDS_API_KEY,
    "region": config.REGION,
    "bookmakers": config.BOOKMAKERS,
    "oddsFormat": odds.ODDS_FORMAT,
    "markets": odds.MARKETS,
    }]

def test_get_odds_basic(monkeypatch):
  game = make_game([
    {"name": "Toronto Maple Leafs", "price": 2.1},
    {"name": "Montreal Canadiens", "price": 1.8},
  ])
  monkeypatch.setattr(odds, "fetch_todays_odds", lambda: [game])

  assert odds.get_odds() == {"home": 1.8, "away": 2.1}

def test_get_odds_full_return(monkeypatch, load_fixture, fake_response):
  data = load_fixture("odds-with-h2h.json")
  monkeypatch.setattr(fetcher.requests, "get", lambda *a, **k: fake_response(data))

  results = odds.get_odds()
  
  assert(results == {"home": 1.95, "away": 1.72})

def test_get_odds_no_matching_market(monkeypatch):
  monkeypatch.setattr(odds.config, "BOOKMAKERS", "testbook")
  game = {
    "home_team": "Montreal Canadiens",
    "away_team": "Toronto Maple Leafs",
    "bookmakers": [
      {"key": "otherbook", "markets": []},
      {"key": "testbook", "markets": [{"key": "spreads", "outcomes": []}]},
    ],
  }
  monkeypatch.setattr(odds, "fetch_todays_odds", lambda: [game])

  with pytest.raises(odds.OddsFetchError):
    odds.get_odds()
