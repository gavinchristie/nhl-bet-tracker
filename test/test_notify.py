import requests

from habs import notify


def test_notify_discord_failure_is_logged(monkeypatch, caplog):
  def fake_post(*a, **k):
    raise requests.ConnectionError("secret-url")

  monkeypatch.setattr(notify.requests, "post", fake_post)
  monkeypatch.setattr(notify.config, "DISCORD_WEBHOOK", "secret-url")

  notify.notify_discord("hi")  # must not raise

  assert "discord failed" in caplog.text
  assert "secret-url" not in caplog.text