import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
TIMEZONE = "Asia/Kolkata"
DEFAULT_CONFIDENCE_THRESHOLD = 0.7

