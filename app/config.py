import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

APP_ENV = os.getenv("APP_ENV", "development")
API_KEY = os.getenv("API_KEY", "change-me")
DATABASE_PATH = BASE_DIR / os.getenv("DATABASE_PATH", "data/personal_api.db")
DEMO_MODE = os.getenv("DEMO_MODE", "true").lower() == "true"

NOTES_DIR = BASE_DIR / os.getenv("NOTES_DLR", "demo_data/notes")