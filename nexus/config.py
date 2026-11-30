
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "")

ZYLA_API_KEY = os.getenv("ZYLA_API_KEY", "")
BETWATCH_API_KEY = os.getenv("BETWATCH_API_KEY", "")

BETFAIR_APP_KEY = os.getenv("BETFAIR_APP_KEY", "")

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

MIN_ODDS = float(os.getenv("MIN_ODDS", "1.70"))
WRONG_LINE_THRESHOLD = float(
    os.getenv("WRONG_LINE_THRESHOLD", "20")
)

NORMAL_SCORE = int(os.getenv("NORMAL_SCORE", "60"))
STRONG_SCORE = int(os.getenv("STRONG_SCORE", "80"))

SCAN_INTERVAL = int(os.getenv("SCAN_INTERVAL", "60"))
