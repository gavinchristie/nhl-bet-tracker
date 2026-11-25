from . import config
import requests

def notify_discord(text):
  try:
    r = requests.post(config.DISCORD_WEBHOOK, json={"content": text}, timeout=10)
    r.raise_for_status()
  except requests.RequestException as e:
    print("discord failed:", e)