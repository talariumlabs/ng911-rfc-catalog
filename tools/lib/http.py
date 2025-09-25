import httpx
from tools.lib.settings import TIMEOUT

def get_text(url: str) -> str:
    with httpx.Client(timeout=TIMEOUT, follow_redirects=True) as c:
        return c.get(url).text
