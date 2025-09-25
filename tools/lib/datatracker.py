def urls_for_rfc(rfc: int) -> dict[str, str]:
    n = str(rfc)
    return {
        "info":        f"https://www.rfc-editor.org/info/rfc{n}",
        "rfc_editor":  f"https://www.rfc-editor.org/rfc/rfc{n}",
        "rfc_editor_txt": f"https://www.rfc-editor.org/rfc/rfc{n}.txt",
        "rfc_editor_xml": f"https://www.rfc-editor.org/rfc/rfc{n}.xml",
        "datatracker": f"https://datatracker.ietf.org/doc/rfc{n}/",
        "datatracker_html": f"https://datatracker.ietf.org/doc/html/rfc{n}",
    }
