# tools/lib/http.py
import httpx
from tools.lib.settings import TIMEOUT

_client = httpx.Client(timeout=TIMEOUT, follow_redirects=True)

def get_text(url: str) -> str:
    return _client.get(url).text

def get_json(url: str) -> dict:
    resp = _client.get(url)
    resp.raise_for_status()
    return resp.json()
