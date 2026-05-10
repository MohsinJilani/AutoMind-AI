from dotenv import load_dotenv
import os

load_dotenv()

class Settings:

    # API
    API_HOST = os.getenv("API_HOST", "127.0.0.1")
    API_PORT = int(os.getenv("API_PORT", 8000))
    DEBUG = os.getenv("DEBUG", "True") == "True"

    # AI
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3")

settings = Settings()