from dotenv import load_dotenv
import os
from pathlib import Path

load_dotenv()

class Settings:

    # API
    API_HOST = os.getenv("API_HOST", "127.0.0.1")
    API_PORT = int(os.getenv("API_PORT", 8000))
    DEBUG = os.getenv("DEBUG", "True") == "True"

    # Storage
    BASE_DIR = Path(__file__).resolve().parent.parent
    CHAT_DB_PATH = os.getenv("CHAT_DB_PATH", str(BASE_DIR / "chat_logs.sqlite3"))
    SUPPORT_DB_PATH = os.getenv("SUPPORT_DB_PATH", str(BASE_DIR / "support_logs.sqlite3"))

    # Support chatbot
    SUPPORT_CONFIDENCE_THRESHOLD = float(os.getenv("SUPPORT_CONFIDENCE_THRESHOLD", 0.55))

    # Car assistant
    ENABLE_LIVE_SCRAPING = os.getenv("ENABLE_LIVE_SCRAPING", "True") == "True"
    MAX_TOP_CARS = int(os.getenv("MAX_TOP_CARS", 3))

    # AI
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3")

settings = Settings()