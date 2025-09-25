# tools/fetcher.py
from __future__ import annotations
import json
from pathlib import Path
from tools.lib.log import info
from tools.lib.rfceditor import load_rfc_meta, load_rfc_text
from tools.lib.datatracker import load_dt_doc, load_dt_relationships, urls_for_rfc
from tools.lib.tokens import count_tokens

DATA = Path("data/seed-index.json")
OUT = Path("derived")

# --- Utilities
import re

_SUFFIX = re.compile(r"\s*\[STANDARDS-TRACK\]\s*$")

# For some reason, many RFCs have this suffix in their abstract when fetching .json metadata, even though it's not
# displayed in user-facing representations. e.g., compare https://www.rfc-editor.org/rfc/rfc5870.html and
# https://www.rfc-editor.org/rfc/rfc5870.json
def strip_standards_track(s: str) -> str:
    """
    If s ends with "[STANDARDS-TRACK]" (optionally with trailing spaces),
    remove that suffix, then trim surrounding whitespace.
    """
    return _SUFFIX.sub("", s).strip()

# --- Rest
def _read_seed() -> list[dict]:
    return json.loads(DATA.read_text(encoding="utf-8"))

def _merge(seed_row: dict, rfce: dict, dt: dict, rel: dict) -> dict:
    rfc = int(seed_row["rfc"])
    urls = urls_for_rfc(rfc)
    status = dt.get("status") or rfce.get("status") or ""
    stream = dt.get("stream") or "IETF"
    # Prefer RFCEditor for published date
    published = rfce.get("published") or dt.get("published") or ""
    info(f"Published:  {published}")
    title = dt.get("title") or rfce.get("title")# or seed_row.get("title","")
    abstract = dt.get("abstract") or rfce.get("abstract") or ""
    abstract = strip_standards_track(abstract)
    base = {
        "rfc": rfc,
        "title": title,
        "abstract": abstract,
        "status": status,
        "stream": stream,
        "published": published,
        "obsoletes": rel.get("obsoletes") or rfce.get("obsoletes", []),
        "updated_by": rel.get("updated_by") or rfce.get("updated_by", []),
        "obsoleted_by": rel.get("obsoleted_by") or rfce.get("obsoleted_by", []),
        "sections_used": [],
        "artifacts": {
            "mime_types": [],
            "sip_headers": [],
            "xml_elems": [],
            "urns": [],
            "dhcp_options": [],
            "dns_labels": []
        },
        "iana_registries": [],
        "references": {
            "normative": [],
            "informative": []
        },
        "summary": {
            "artifacts": [],
            "ng911_use": seed_row.get("ng911_use", ""),
            "gotchas": []
        },
        "provenance": {
            "source_urls": [
                urls["rfc_editor"],
                urls["datatracker"]
            ],
            "model": "",
            "prompt_version": "",
            "input_hash": ""
        },
        "validation": {
            "schema_ok": True, #TODO
            "guardrails": {
                "required_terms_present": [],
                "unknown_artifacts": [],
                "links_ok": True
        }},
        "last_checked": ""
    }

    # --- Add raw text token statistics (for chunking/cost planning) ---
    _txt = load_rfc_text(rfc)
    base["raw_text_tokens"] = count_tokens(_txt)            # OpenAI-style token estimate
    base["raw_text_chars"]  = len(_txt)                     # optional, handy context
    base["token_encoding"]  = "cl100k_base"                 # default used in count_tokens()


    return base

def _write_if_changed(path: Path, data: dict) -> None:
    old = path.read_text(encoding="utf-8") if path.exists() else ""
    new = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    if new != old:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(new, encoding="utf-8")
        info(f"updated → {path}")
    else:
        info(f"no change → {path.name}")

def refresh_all() -> None:
    seed = _read_seed()
    for row in seed:
        rfc = int(row["rfc"])
        info(f"fetching RFC {rfc}")
        try:
            rfce = load_rfc_meta(rfc)
        except Exception as e:
            info(f"RFC Editor JSON failed for {rfc}: {e}"); rfce = {}
        try:
            rfctxt = load_rfc_text(rfc)
        except Exception as e:
            info(f"RFC Editor TXT failed for {rfc}: {e}"); rfctxt = {}
        try:
            dt = load_dt_doc(rfc)
        except Exception as e:
            info(f"Datatracker doc failed for {rfc}: {e}"); dt = {}
        try:
            rel = load_dt_relationships(rfc)
        except Exception as e:
            info(f"Datatracker relationships failed for {rfc}: {e}"); rel = {}
        data = _merge(row, rfce, dt, rel)
        _write_if_changed(OUT / f"rfc{rfc}.json", data)
