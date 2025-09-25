# tools/lib/rfceditor.py
from typing import Dict, Any
from tools.lib.http import get_json, get_text
from tools.lib.urls import urls_for_rfc

def load_rfc_meta(rfc: int) -> Dict[str, Any]:
    """RFC Editor per-RFC JSON: title, authors, status, dates, relations (when present)."""
    j = get_json(urls_for_rfc(rfc)["rfc_editor_json"])
    title = j.get("title") or ""
    abstract = (j.get("abstract") or "").strip()
    status = (j.get("current_status") or j.get("status") or "").upper()
    published = (j.get("pub_date") or j.get("publication_date") or "")
    obsoletes = [int(x.replace("RFC","").strip()) for x in j.get("obsoletes", []) if isinstance(x, str)]
    obsoleted_by = [int(x.replace("RFC","").strip()) for x in j.get("obsoleted_by", []) if isinstance(x, str)]
    updated_by = [int(x.replace("RFC","").strip()) for x in j.get("updated_by", []) if isinstance(x, str)]
    return {
        "title": title,
        "abstract": abstract,
        "status": status,
        "published": published,
        "obsoletes": obsoletes,
        "obsoleted_by": obsoleted_by,
        "updated_by": updated_by,
    }

def load_rfc_text(rfc: int) -> str:
    """Text of an RFC from RFC editor."""
    t = get_text(urls_for_rfc(rfc)["rfc_editor_txt"])
    return t
