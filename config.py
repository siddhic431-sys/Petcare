import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_USE_SIMULATION = os.getenv("GEMINI_USE_SIMULATION", "false").strip().lower() in {"1", "true", "yes", "y"}
