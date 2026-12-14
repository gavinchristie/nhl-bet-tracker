from unittest.mock import Mock

from requests import RequestException
from habs import config, fetcher, nhl
import json
import pytest

def test_fetching_when_always_rate_limited(monkeypatch):
  monkeypatch.setattr(fetcher.requests, "get", lambda *a, **k: fake_request_response(status=429))
  monkeypatch.setattr(fetcher.time, "sleep", lambda s: None)

  with pytest.raises(RequestException):
    fetcher.get_json("the_url.com")

def test_reg_schedule_when_not_retryable_response(monkeypatch):
  monkeypatch.setattr(fetcher.requests, "get", lambda *a, **k: fake_request_response(status=404))
  monkeypatch.setattr(fetcher.time, "sleep", lambda s: None)

  with pytest.raises(RequestException):
    fetcher.get_json("the_url.com")