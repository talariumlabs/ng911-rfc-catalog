# tools/lib/datatracker.py
from typing import Dict, Any, List
from tools.lib.http import get_json
from tools.lib.log import info

def urls_for_rfc(rfc: int) -> Dict[str, str]:
    n = str(rfc)
    return {
        "info":             f"https://www.rfc-editor.org/info/rfc{n}",
        "rfc_editor":       f"https://www.rfc-editor.org/rfc/rfc{n}",
        "rfc_editor_txt":   f"https://www.rfc-editor.org/rfc/rfc{n}.txt",
        "rfc_editor_xml":   f"https://www.rfc-editor.org/rfc/rfc{n}.xml",
        "datatracker":      f"https://datatracker.ietf.org/doc/rfc{n}/",
        "datatracker_html": f"https://datatracker.ietf.org/doc/html/rfc{n}",
        "datatracker_api":  f"https://datatracker.ietf.org/api/v1/doc/document/rfc{n}/",
        "relationships":    f"https://datatracker.ietf.org/api/v1/doc/relateddocument/?doc=rfc{n}"
    }

def load_dt_doc(rfc: int) -> Dict[str, Any]:
    j = get_json(urls_for_rfc(rfc)["datatracker_api"])
    title = j.get("title") or ""
    abstract = (j.get("abstract") or "").strip()
    #stream = (j.get("stream") or {}).get("name") or "IETF"
    time = j.get("time") or ""
    published = (time[:10] if time else "")
    # Normalize state e.g., "Proposed Standard" → "PS"
    state = (j.get("intended_std_level") or j.get("std_level") or j.get("type") or "")
    state = (state or "").upper()
    status = ("PS" if "PROPOSED" in state else
              "STD" if "STANDARD" in state and "INTERNET" in state else
              "BCP" if "BCP" in state else
              "INFO" if "INFO" in state or "INFORMATIONAL" in state else
              "EXP" if "EXPERIMENTAL" in state else "INFO")
    #return {"title": title, "abstract": abstract, "stream": stream, "published": published, "status": status}
    return {"title": title, "abstract": abstract, "published": published, "status": status}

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
