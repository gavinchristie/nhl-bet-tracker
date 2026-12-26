from datetime import date

import pytest

from habs import config, fetcher, nhl


def test_profit():
  assert nhl.profit(1, 1.75, "W") == pytest.approx(0.75)

def test_loss_profit():
  assert nhl.profit(1, 1.75, "L") == -1

def test_determine_correct_team(load_fixture):
  og = load_fixture("one-game-finished-win.json")
  assert(nhl.determine_if_team(og["awayTeam"]))

def test_determine_wrong_team(load_fixture):
  og = load_fixture("one-game-finished-win.json")
  assert(not nhl.determine_if_team(og["homeTeam"]))

def test_compare_team_name_with_accent(load_fixture):
  og = load_fixture("one-game-finished-win.json")
  assert(nhl.compare_team_names(og["awayTeam"]["placeName"]["default"], "Montreal"))

def test_compare_team_name():
  assert(nhl.compare_team_names("Montreal", "Montreal"))

def test_compare_different_team_names():
  assert(not nhl.compare_team_names("Toronto", "Montreal"))

def test_determine_win(load_fixture):
  og = load_fixture("one-game-finished-win.json")
  assert(nhl.determine_result(og["awayTeam"], og["homeTeam"]) == "W")

def test_determine_lose(load_fixture):
  og = load_fixture("one-game-finished-loss.json")
  assert(nhl.determine_result(og["awayTeam"], og["homeTeam"]) == "L")

def test_determine_otl(load_fixture):
  og = load_fixture("one-game-finished-otl.json")
  assert(nhl.determine_result(og["awayTeam"], og["homeTeam"]) == "L")

def test_get_common_name_home(load_fixture):
  og = load_fixture("one-game-finished-win.json")
  assert(nhl.get_common_name(og, "TOR") == "Toronto Maple Leafs")

def test_get_common_name_away(load_fixture):
  og = load_fixture("one-game-finished-loss.json")
  assert(nhl.get_common_name(og, "CAR") == "Carolina Hurricanes")

def test_get_next_game(monkeypatch, load_fixture, fake_response):
  data = load_fixture("club-schedule-season.json")
  monkeypatch.setattr(fetcher.requests, "get", lambda *a, **k: fake_response(data))
  correct_data = load_fixture("next-game.json")

  result = nhl.next_game(config.TEAM)

  assert(result == correct_data)

def test_get_last_game(monkeypatch, load_fixture, fake_response):
  data = load_fixture("club-schedule-season.json")
  monkeypatch.setattr(fetcher.requests, "get", lambda *a, **k: fake_response(data))
  correct_data = load_fixture("last-game.json")

  result = nhl.last_game(config.TEAM)

  assert(result == correct_data)

def test_get_future_games(monkeypatch, load_fixture, fake_response):
  data = load_fixture("club-schedule-season.json")
  monkeypatch.setattr(fetcher.requests, "get", lambda *a, **k: fake_response(data))
  correct_data = load_fixture("future-games.json")

  result = nhl.get_future_games(config.TEAM)

  assert(result == correct_data)

def test_get_past_games(monkeypatch, load_fixture, fake_response):
  data = load_fixture("club-schedule-season.json")
  monkeypatch.setattr(fetcher.requests, "get", lambda *a, **k: fake_response(data))
  correct_data = load_fixture("past-games.json")

  result = nhl.get_past_games(config.TEAM)

  assert(result == correct_data)

def test_get_regular_season_games(monkeypatch, load_fixture, fake_response):
  data = load_fixture("club-schedule-season.json")
  monkeypatch.setattr(fetcher.requests, "get", lambda *a, **k: fake_response(data))
  correct_data = load_fixture("all-reg-season-games.json")

  result = nhl.get_reg_schedule(config.TEAM)

  assert(result == correct_data)

def test_get_game_state_correct_url(monkeypatch):
  urls = []

  def fake_get_json(url, **kwargs):
    urls.append(url)
    return {"game": []}
  
  monkeypatch.setattr(nhl.fetcher, "get_json", fake_get_json)
  
  nhl.get_game_state(123)
  
  assert urls == [f"{nhl.BASE}/gamecenter/123/landing"]

def test_get_reg_schedule_correct_url(monkeypatch):
  urls = []
  team = "best-team"

  def fake_get_json(url, **kwargs):
    urls.append(url)
    return {"games": []}
  
  monkeypatch.setattr(nhl.fetcher, "get_json", fake_get_json)
  
  nhl.get_reg_schedule(team)
  
  assert urls == [f"{nhl.BASE}/club-schedule-season/{team.upper()}/now"]
  
def test_non_existant_next_game_has_exception(monkeypatch):
  def fake_get_future_games(team):
    return []

  team = "best-team"
  monkeypatch.setattr(nhl, "get_future_games", fake_get_future_games)
  
  with pytest.raises(nhl.GameFetchError, match=f"no upcoming games for {team}"):
    nhl.next_game(team)
    
class FakeDate(date):
  @classmethod
  def today(cls):
    return cls(2026, 12, 26)

@pytest.mark.parametrize("game_date, expected", [
  ("2026-12-26", True),
  ("2026-12-27", False),
])
def test_game_today(monkeypatch, game_date, expected):
  monkeypatch.setattr(nhl, "date", FakeDate)
  
  assert nhl.determine_if_game_today({"gameDate": game_date}) is expected

def test_get_goals(monkeypatch, load_fixture, fake_response):
  data = load_fixture("game-results.json")
  monkeypatch.setattr(fetcher.requests, "get", lambda *a, **k: fake_response(data))
  correct_data = load_fixture("goals-from-game-results.json")
  
  result = nhl.get_goals(data)
  
  assert(result == correct_data)

def test_print_next_game(load_fixture):
  data = load_fixture("next-game.json")
  assert(nhl.print_next_game(data) == "Canadiens de Montréal @ Columbus Blue Jackets, 2026-12-12 13:00")

def test_print_prev_game_shootout(load_fixture):
  data = load_fixture("one-game-finished-so.json")
  assert(nhl.print_prev_game_wo_goals(data) == "Detroit Red Wings @ Canadiens de Montréal: 0-1 (SO)")

def test_print_prev_game_with_goals(monkeypatch, load_fixture):
  data = load_fixture("game-descriptor-for-game-results.json")
  post_game_data = load_fixture("game-results.json")

  def fake_get_goals(game_id):
    goals = []
    for period in post_game_data.get("summary", {}).get("scoring", []):
      goals.extend(period.get("goals", []))
    return goals

  monkeypatch.setattr(nhl, "get_goals", fake_get_goals)
  assert(nhl.print_prev_game(data) == "Canadiens de Montréal @ Colorado Avalanche: 0-6\nCOL: Logan O'Connor (1)\nCOL: Artturi Lehkonen (16)\n	Cale Makar (19), Martin Necas (17)\nCOL (PP): Devon Toews (8)\n	T.J. Hughes (10), Brock Nelson (9)\nCOL: Devon Toews (9)\n	Cale Makar (20), T.J. Hughes (11)\nCOL: Martin Necas (11)\n	Artturi Lehkonen (7), Brock Nelson (10)\nCOL (PP): Gabriel Landeskog (9)\n	Martin Necas (18), Cale Makar (21)\n")