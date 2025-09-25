# tools/lib/datatracker.py
from typing import Dict, Any, List
from tools.lib.http import get_json
from tools.lib.urls import urls_for_rfc
from tools.lib.log import info

def _normalize_std_level(std_level: str) -> str:
    if std_level == "/api/v1/name/stdlevelname/ps/":
        return "Proposed Standard"
    elif std_level == "/api/v1/name/stdlevelname/inf/":
        return "Informational"
    elif std_level == "/api/v1/name/stdlevelname/bcp/":
        return "Best Current Practice"
    elif std_level == "/api/v1/name/stdlevelname/exp/":
        return "Experimental"
    else:
        raise ValueError(
            f"Unknown std_level from DataTracker: {std_level}"
        )


def load_dt_doc(rfc: int) -> Dict[str, Any]:
    j = get_json(urls_for_rfc(rfc)["datatracker_api"])
    title = j.get("title") or ""
    abstract = (j.get("abstract") or "").strip()
    #stream = (j.get("stream") or {}).get("name") or "IETF"
    time = j.get("time") or ""
    # This value is unreliable or has unclear semantics: e.g., reports RFC4119 (published in 2005) with a year of 2020
    std_level = j.get("std_level") #or j.get("intended_std_level")
    std_level = _normalize_std_level(std_level)
    info(f"Level of RFC{rfc}: {status}")
    return {
        "title": title,
        "abstract": abstract,
        "published": time,
        "status": std_level}

def load_dt_relationships(rfc: int) -> Dict[str, List[int]]:
    j = get_json(urls_for_rfc(rfc)["relationships"])
    obsoletes, obsoleted_by, updated_by = [], [], []
    for rel in j.get("results", []):
        reltype = (rel.get("relationship", {}).get("name") or "").lower()
        src = rel.get("source", {}).get("name") or ""
        tgt = rel.get("target", {}).get("name") or ""
        # Names look like "rfc6442" or "draft-..."; keep only RFCs
        def as_num(s: str) -> int | None:
            return int(s.replace("rfc","")) if s.startswith("rfc") and s[3:].isdigit() else None
        s, t = as_num(src), as_num(tgt)
        if reltype == "obsoletes" and s == rfc and t: obsoletes.append(t)
        if reltype == "obsoleted-by" and t == rfc and s: obsoleted_by.append(s)
        if reltype == "updated-by" and t == rfc and s: updated_by.append(s)
        if reltype == "updates" and s == rfc and t:   # normalize “updates” the other way
            updated_by.append(t)  # optional, depending on API shape
    return {
        "obsoletes": sorted(set(obsoletes)),
        "obsoleted_by": sorted(set(obsoleted_by)),
        "updated_by": sorted(set(updated_by))
    }
