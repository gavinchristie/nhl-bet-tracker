from unittest.mock import Mock

from requests import RequestException
from habs import config, nhl
import json
import pytest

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

def fake_request_response(data, status=200):
  m = Mock()
  m.status_code = status
  m.json.return_value = data
  return m

def test_get_next_game(monkeypatch, load_fixture):
  data = load_fixture("club-schedule-season.json")
  monkeypatch.setattr(nhl.requests, "get", lambda *a, **k: fake_request_response(data))
  correct_data = load_fixture("next-game.json")

  result = nhl.next_game(config.TEAM)

  assert(result == correct_data)

def test_get_last_game(monkeypatch, load_fixture):
  data = load_fixture("club-schedule-season.json")
  monkeypatch.setattr(nhl.requests, "get", lambda *a, **k: fake_request_response(data))
  correct_data = load_fixture("last-game.json")

  result = nhl.last_game(config.TEAM)

  assert(result == correct_data)

def test_get_future_games(monkeypatch, load_fixture):
  data = load_fixture("club-schedule-season.json")
  monkeypatch.setattr(nhl.requests, "get", lambda *a, **k: fake_request_response(data))
  correct_data = load_fixture("future-games.json")

  result = nhl.get_future_games(config.TEAM)

  assert(result == correct_data)

def test_get_past_games(monkeypatch, load_fixture):
  data = load_fixture("club-schedule-season.json")
  monkeypatch.setattr(nhl.requests, "get", lambda *a, **k: fake_request_response(data))
  correct_data = load_fixture("past-games.json")

  result = nhl.get_past_games(config.TEAM)

  assert(result == correct_data)

def test_get_regular_season_games(monkeypatch, load_fixture):
  data = load_fixture("club-schedule-season.json")
  monkeypatch.setattr(nhl.requests, "get", lambda *a, **k: fake_request_response(data))
  correct_data = load_fixture("all-reg-season-games.json")

  result = nhl.get_reg_schedule(config.TEAM)

  assert(result == correct_data)

def test_fetching_when_always_rate_limited(monkeypatch):
  monkeypatch.setattr(nhl.requests, "get", lambda *a, **k: fake_request_response(status=429))
  monkeypatch.setattr(nhl.time, "sleep", lambda s: None)

  with pytest.raises(RequestException):
    nhl.get_json("the_url.com")

def test_reg_schedule_when_not_retryable_response(monkeypatch):
  monkeypatch.setattr(nhl.requests, "get", lambda *a, **k: fake_request_response(status=404))
  monkeypatch.setattr(nhl.time, "sleep", lambda s: None)

  with pytest.raises(RequestException):
    nhl.get_json("the_url.com")
