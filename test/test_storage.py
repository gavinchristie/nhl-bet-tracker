from habs import fetcher, odds


def test_get_odds_full_return(monkeypatch, load_fixture, fake_response):
  data = load_fixture("odds-with-h2h.json")  
  monkeypatch.setattr(fetcher.requests, "get", lambda *a, **k: fake_response(data))

  results = odds.get_odds()
  
  assert(results == {"home": 1.95, "away": 1.72})