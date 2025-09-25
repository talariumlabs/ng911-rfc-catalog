# tools/lib/rfceditor.py
from typing import Dict, Any
from tools.lib.http import get_json, get_text
from tools.lib.urls import urls_for_rfc

def load_rfc_meta(rfc: int) -> Dict[str, Any]:
    """RFC Editor per-RFC JSON: title, authors, status, dates, relations (when present)."""
    j = get_json(urls_for_rfc(rfc)["rfc_editor_json"])
    # Field names vary a bit across ages; be defensive:
    title = j.get("title") or j.get("doc_title") or ""
    status = (j.get("current_status") or j.get("status") or "").upper()
    pub = (j.get("pub_date") or j.get("publication_date") or "")[:10]
    obsoletes = [int(x.replace("RFC","").strip()) for x in j.get("obsoletes", []) if isinstance(x, str)]
    obsoleted_by = [int(x.replace("RFC","").strip()) for x in j.get("obsoleted_by", []) if isinstance(x, str)]
    updated_by = [int(x.replace("RFC","").strip()) for x in j.get("updated_by", []) if isinstance(x, str)]
    abstract = (j.get("abstract") or "").strip()
    return {
        "title": title, "status": status, "published": pub,
        "obsoletes": obsoletes, "obsoleted_by": obsoleted_by, "updated_by": updated_by,
        "abstract": abstract
    }

def load_rfc_text(rfc: int) -> str:
    """Text of an RFC from RFC editor."""
    t = get_text(urls_for_rfc(rfc)["rfc_editor_txt"])
    return t
