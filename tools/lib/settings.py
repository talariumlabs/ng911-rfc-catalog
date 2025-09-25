import os

TIMEOUT = float(os.getenv("RFSITE_TIMEOUT", "20"))
CACHE_DIR = os.getenv("RFSITE_CACHE_DIR", ".cache/http")
SUMMARY_ENABLED = bool(os.getenv("OPENAI_API_KEY"))
SUMMARY_MODEL = os.getenv("RFSITE_SUMMARY_MODEL", "gpt-5-thinking-2025-09")
