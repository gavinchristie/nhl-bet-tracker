
import pytest
from requests import RequestException

from habs import fetcher


def test_fetching_when_always_rate_limited(monkeypatch, fake_response):
  monkeypatch.setattr(fetcher.requests, "get", lambda *a, **k: fake_response(status=429))
  monkeypatch.setattr(fetcher.time, "sleep", lambda s: None)

  with pytest.raises(RequestException):
    fetcher.get_json("the_url.com")

def test_reg_schedule_when_not_retryable_response(monkeypatch, fake_response):
  monkeypatch.setattr(fetcher.requests, "get", lambda *a, **k: fake_response(status=404))
  monkeypatch.setattr(fetcher.time, "sleep", lambda s: None)

  with pytest.raises(RequestException):
    fetcher.get_json("the_url.com")