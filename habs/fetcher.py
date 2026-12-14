import requests
import time

import logging
logger = logging.getLogger(__name__)

RETRY_STATUSES = {429, 500, 502, 503, 504}

def get_json(url, retries=3, **kwargs):
  for attempt in range(retries):
    wait = 30 * (attempt + 1)
    try:
      r = requests.get(url, timeout=10, **kwargs)
    except:
      logger.warning("request to %s failed, attempt %d", url, attempt + 1)
    else:
      if r.status_code not in RETRY_STATUSES:
        r.raise_for_status() # if it doesn't make sense to retry, immediately raise status
        return r.json()
      wait = int(r.headers.get("Retry-After", wait))
      logger.warning("%s from %s, attempt %d", r.status_code, url, attempt + 1)
      if attempt < retries - 1:
        time.sleep(wait)
  raise requests.RequestException(f"gave up after {retries} tries: {url}")
