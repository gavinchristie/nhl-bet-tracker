import os

from dotenv import load_dotenv

load_dotenv()

ODDS_API_KEY = os.environ["ODDS_API_KEY"] # raises KeyError if missing
TEAM = os.environ["TEAM"]
SEASON = os.environ["SEASON"]
TIMEZONE = os.environ["TIMEZONE"]
DISCORD_WEBHOOK = os.environ["DISCORD_WEBHOOK"]
REGION=os.environ["REGION"]
BOOKMAKERS=os.environ["BOOKMAKERS"]
