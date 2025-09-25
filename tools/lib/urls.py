from typing import Dict

# tools/lib/urls.py
def urls_for_rfc(rfc: int) -> Dict[str, str]:
    n = str(rfc)
    return {
        "info":             f"https://www.rfc-editor.org/info/rfc{n}",
        "rfc_editor":       f"https://www.rfc-editor.org/rfc/rfc{n}",
        "rfc_editor_txt":   f"https://www.rfc-editor.org/rfc/rfc{n}.txt",
        "rfc_editor_json":  f"https://www.rfc-editor.org/rfc/rfc{n}.json",
        "rfc_editor_xml":   f"https://www.rfc-editor.org/rfc/rfc{n}.xml",
        "datatracker":      f"https://datatracker.ietf.org/doc/rfc{n}/",
        "datatracker_html": f"https://datatracker.ietf.org/doc/html/rfc{n}",
        "datatracker_api":  f"https://datatracker.ietf.org/api/v1/doc/document/rfc{n}/",
        "relationships":    f"https://datatracker.ietf.org/api/v1/doc/relateddocument/?doc=rfc{n}"
    }
