# tools/lib/http.py
from __future__ import annotations
import json, time, shutil
from pathlib import Path
from hashlib import sha256
import httpx
from tools.lib.settings import TIMEOUT, CACHE_DIR, CACHE_ONLY, CACHE_TTL
from tools.lib.log import info

_client = httpx.Client(timeout=TIMEOUT, follow_redirects=True)
_CACHE = Path(CACHE_DIR)
_CACHE.mkdir(parents=True, exist_ok=True)


def _paths(url: str) -> tuple[Path, Path]:
    key = sha256(url.encode("utf-8")).hexdigest()
    return _CACHE / f"{key}.body", _CACHE / f"{key}.meta.json"


def _now() -> int:
    return int(time.time())


def _fetch_with_cache(url: str) -> tuple[bytes, dict]:
    info(f"Fetch URL: {url}")
    body_p, meta_p = _paths(url)
    meta = {}
    if meta_p.exists():
        try:
            meta = json.loads(meta_p.read_text(encoding="utf-8"))
        except Exception:
            meta = {}

    # Offline/"cache only" mode
    if CACHE_ONLY:
        if body_p.exists():
            return body_p.read_bytes(), meta
        raise RuntimeError(f"cache-miss for {url} with RFCSITE_CACHE_ONLY=1")

    # TTL: if entry is fresh, use it without a network request
    if body_p.exists() and meta.get("fetched_at") is not None and CACHE_TTL > 0:
        if _now() - int(meta["fetched_at"]) < CACHE_TTL:
            info(f"Cache hit for {url}")
            return body_p.read_bytes(), meta

    info(f"Cache miss (or cache expired) for {url}")
    # Prepare conditional headers for revalidation
    headers = {}
    if meta.get("etag"):
        headers["If-None-Match"] = meta["etag"]
    if meta.get("last_modified"):
        headers["If-Modified-Since"] = meta["last_modified"]

    resp = _client.get(url, headers=headers)

    if resp.status_code == 304 and body_p.exists():
        # Not modified; bump timestamp
        info(f"Received 304 (Not Modified) for {url}")
        meta["fetched_at"] = _now()
        meta_p.write_text(json.dumps(meta, indent=2), encoding="utf-8")
        return body_p.read_bytes(), meta

    resp.raise_for_status()
    body = resp.content
    new_meta = {
        "url": url,
        "status_code": resp.status_code,
        "content_type": resp.headers.get("Content-Type"),
        "etag": resp.headers.get("ETag"),
        "last_modified": resp.headers.get("Last-Modified"),
        "fetched_at": _now(),
    }
    body_p.write_bytes(body)
    meta_p.write_text(json.dumps(new_meta, indent=2), encoding="utf-8")
    return body, new_meta


def get_json(url: str) -> dict:
    body, _ = _fetch_with_cache(url)
    # RFC Editor/Datatracker always return UTF-8 JSON
    return json.loads(body.decode("utf-8"))


def get_text(url: str) -> str:
    body, _ = _fetch_with_cache(url)
    return body.decode("utf-8", "replace")


def clear_cache() -> None:
    shutil.rmtree(_CACHE, ignore_errors=True)
    _CACHE.mkdir(parents=True, exist_ok=True)
