import json
import os
from pathlib import Path
from unittest.mock import Mock

import pytest
import requests

os.environ.setdefault("ODDS_API_KEY", "test-key")
os.environ.setdefault("DISCORD_WEBHOOK", "http://localhost/fake")
os.environ.setdefault("TEAM", "MTL")
os.environ.setdefault("SEASON", "20242025")
os.environ.setdefault("TIMEZONE", "America/Toronto")
os.environ.setdefault("REGION", "CA")
os.environ.setdefault("BOOKMAKERS", "bets")

FIXTURES = Path(__file__).parent / "fixtures"

@pytest.fixture
def load_fixture():
  def _load(name):
    with open(FIXTURES / name) as f:
      return json.load(f)
  return _load


@pytest.fixture
def fake_response():
  def make(data=None, status=200, headers=None):
    m = Mock()
    m.status_code = status
    m.json.return_value = data
    m.headers = headers or {}
    if status >= 400:
      m.raise_for_status.side_effect = requests.HTTPError(f"{status} error", response=m)  # noqa: F821
    return m
  return make
