import logging
import time

import requests

logger = logging.getLogger(__name__)

RETRY_STATUSES = {429, 500, 502, 503, 504}

def get_json(url, retries=3, **kwargs):
  error = None
  for attempt in range(retries):
    wait = 30 * (attempt + 1)
    try:
      r = requests.get(url, timeout=10, **kwargs)
    except requests.RequestException as e:
      error = e
      logger.warning("request to %s failed, attempt %d: %s", url, attempt + 1, e)
    else:
      if r.status_code not in RETRY_STATUSES:
        r.raise_for_status() # if it doesn't make sense to retry, immediately raise status
        return r.json()
      error = requests.HTTPError(f"{r.status_code} from {url}", response=r)
      wait = int(r.headers.get("Retry-After", wait))
      logger.warning("%s from %s, attempt %d", r.status_code, url, attempt + 1)

    if attempt < retries - 1:
      time.sleep(wait)

  raise requests.RequestException(f"gave up after {retries} tries: {url}") from error
