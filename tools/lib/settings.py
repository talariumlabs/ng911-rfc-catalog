# tools/lib/settings.py
import os
from pathlib import Path

def _as_bool(v: str | None) -> bool:
    return str(v).lower() in {"1", "true", "yes", "on"}

def _load_dotenv():
    # Prefer python-dotenv if installed; otherwise use a minimal fallback.
    path = Path(os.getenv("RFCSITE_ENV_FILE", ".env"))
    try:
        from dotenv import load_dotenv  # optional dependency
        load_dotenv(dotenv_path=path)
        return
    except Exception:
        pass
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if not s or s.startswith("#") or "=" not in s:
                continue
            k, v = s.split("=", 1)
            k, v = k.strip(), v.strip().strip("'\"")
            os.environ.setdefault(k, v)  # do not override real env

_load_dotenv()

# Timeout grade period for HTTP requests
TIMEOUT      = float(os.getenv("RFCSITE_TIMEOUT", "20"))
# # Cache directory for upstream pages (e.g., Datatracker, RFC Editor, etc.)
CACHE_DIR    = os.getenv("RFCSITE_CACHE_DIR", ".cache/http")
# If True, never initiate HTTP requests (so a cache miss becomes a runtime error)
CACHE_ONLY   = _as_bool(os.getenv("RFCSITE_CACHE_ONLY", "0"))
# Cache validity in seconds (0 = always bypass cache)
CACHE_TTL    = int(os.getenv("RFCSITE_CACHE_TTL", "0"))
SUMMARY_ENABLED = _as_bool(os.getenv("RFCSITE_SUMMARY_ENABLED", "0")) or bool(os.getenv("OPENAI_API_KEY"))
SUMMARY_PROMPT_ID       = os.getenv("RFCSITE_SUMMARY_PROMPT_ID", "mpt_68d5c6c110f48194826b073ebec999320b72462fad6819ba")
SUMMARY_PROMPT_VERSION  = os.getenv("RFCSITE_SUMMARY_PROMPT_VERSION", "1")
