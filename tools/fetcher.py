from __future__ import annotations
import json, os
from pathlib import Path
from tools.lib.log import info
from tools.lib.datatracker import urls_for_rfc

DATA = Path("data/seed-index.json")
OUT = Path("derived")

def refresh_all() -> None:
    seed = json.loads(Path(DATA).read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    for row in seed:
        rfc = int(row["rfc"])
        dest = OUT / f"rfc{rfc}.json"
        if dest.exists():  # idempotent: don’t clobber manual edits yet
            info(f"derived exists → RFC {rfc}")
            continue
        info(f"seed→derived bootstrap → RFC {rfc}")
        u = urls_for_rfc(rfc)
        data = {
            "rfc": rfc, "status": "INFO", "stream": "IETF", "published": "1970-01-01",
            "obsoletes": [], "updated_by": [], "obsoleted_by": [],
            "abstract": "", "sections_used": [], "artifacts": {
                "mime_types": [], "sip_headers": [], "xml_elems": [],
                "urns": [], "dhcp_options": [], "dns_labels": []
            },
            "iana_registries": [], "references": {"normative": [], "informative": []},
            "summary": {"problem": "", "mechanism": "", "artifacts": [],
                        "ng911_use": row.get("ng911_use",""), "gotchas": []},
            "provenance": {"source_urls": [u["rfc_editor"], u["datatracker"]],
                           "model": "", "prompt_version": "", "input_hash": ""},
            "validation": {"schema_ok": True, "guardrails": {
                "required_terms_present": [], "unknown_artifacts": [], "links_ok": True}},
            "last_checked": ""
        }
        dest.write_text(json.dumps(data, indent=2), encoding="utf-8")
