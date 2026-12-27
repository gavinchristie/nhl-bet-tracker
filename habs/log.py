import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


def setup(path="logs/habs.log"):
  Path(path).parent.mkdir(parents=True, exist_ok=True)
  handler = RotatingFileHandler(path, maxBytes=1_000_000, backupCount=3)
  handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
  logging.basicConfig(level=logging.INFO, handlers=[handler, logging.StreamHandler()])