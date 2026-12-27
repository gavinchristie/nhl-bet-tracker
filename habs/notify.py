import logging

import requests

from . import config

logger = logging.getLogger(__name__)

def notify_discord(text):
  try:
    r = requests.post(config.DISCORD_WEBHOOK, json={"content": text}, timeout=10)
    r.raise_for_status()
  except requests.RequestException as e:
    status = getattr(e.response, "status_code", None)
    logger.warning("discord failed: %s (status %s)", type(e).__name__, status)