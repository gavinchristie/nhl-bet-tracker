import json
from pathlib import Path
import pytest
import os

os.environ.setdefault("ODDS_API_KEY", "test-key")
os.environ.setdefault("DISCORD_WEBHOOK", "http://localhost/fake")
os.environ.setdefault("TEAM", "MTL")

FIXTURES = Path(__file__).parent / "fixtures"

@pytest.fixture
def load_fixture():
  def _load(name):
    with open(FIXTURES / name) as f:
      return json.load(f)
  return _load