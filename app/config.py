"""Configuration — reads from .env"""
import os
from dotenv import load_dotenv

load_dotenv()

GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")
MODEL_NAME: str     = os.getenv("MODEL_NAME", "gemini-3.5-flash")
MAX_RETRIES: int    = int(os.getenv("MAX_RETRIES", "3"))
LOG_LEVEL: str      = os.getenv("LOG_LEVEL", "INFO")
OUTPUT_DIR: str     = os.getenv("OUTPUT_DIR", "./outputs")

os.makedirs(OUTPUT_DIR, exist_ok=True)
