import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

APP_ENV = os.getenv("APP_ENV", "development")
API_KEY = os.getenv("API_KEY", "change-me")
DEMO_MODE = os.getenv("DEMO_MODE", "true").lower() == "true"

REAL_DATABASE_PATH = BASE_DIR / os.getenv("DATABASE_PATH", "data/personal_api.db")
DEMO_DATABASE_PATH = BASE_DIR / "data/demo.db"
DATABASE_PATH = DEMO_DATABASE_PATH if DEMO_MODE else REAL_DATABASE_PATH
LOG_PATH = BASE_DIR / "data/personal_api.log"

NOTES_DIR = BASE_DIR / os.getenv("NOTES_DIR", "demo_data/notes")

GITHUB_USERNAME = os.getenv("GITHUB_USERNAME", "")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")

TOKEN_ENCRYPTION_KEY = os.getenv("TOKEN_ENCRYPTION_KEY", "")