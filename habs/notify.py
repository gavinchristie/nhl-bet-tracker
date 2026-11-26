from . import config
import requests

import logging
logger = logging.getLogger(__name__)

def notify_discord(text):
  try:
    r = requests.post(config.DISCORD_WEBHOOK, json={"content": text}, timeout=10)
    r.raise_for_status()
  except requests.RequestException as e:
    logger.warning("discord failed:", e)