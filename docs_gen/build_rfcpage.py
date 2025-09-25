import json, glob, re
from pathlib import Path
from mkdocs_gen_files import open as mopen
from tools.lib.urls import urls_for_rfc

seed = {int(x["rfc"]): x for x in json.loads(Path("data/seed-index.json").read_text("utf-8"))}


seed = {int(x["rfc"]): x for x in json.loads(Path("data/seed-index.json").read_text("utf-8"))}

FACET_CLASS = {
    "Representation": "rep", "Acquisition": "acq", "Routing": "rte",
    "Conveyance": "conv", "Framework": "frm", "Privacy": "priv",
}

def _badge(f):
    return f'<span class="badge {FACET_CLASS.get(f, '')}">{f}</span>'

def _year(published: str) -> str:
    m = re.search(r"\b(19|20)\d{2}\b", published or "")
    return m.group(0) if m else ""

def _demote_headings(md: str, levels: int = 1) -> str:
    """Demote Markdown heading levels by `levels` (e.g., # -> ##).
    Caps at ###### and preserves code fences.
    """
    def repl(m):
        hashes, rest = m.group(1), m.group(2)
        new = '#' * min(6, len(hashes) + levels)
        return f"{new}{rest}"
    # Skip code fences: negative lookbehind for ``` blocks not trivial; simple approach: process non-fence lines only.
    out = []
    in_code = False
    for line in md.splitlines(keepends=False):
        if line.strip().startswith("```"):
            in_code = not in_code
            out.append(line)
            continue
        if not in_code:
            line = re.sub(r"^(#{1,6})([ \t].*)$", repl, line)
        out.append(line)
    return "\n".join(out)

for path in sorted(glob.glob("derived/rfc*.json"), key=lambda p: int(Path(p).stem[3:])):
    data = json.loads(Path(path).read_text("utf-8"))
    rfc = data["rfc"]
    srow = seed.get(rfc, {})

    title = data.get("title")
    abstract = data.get("abstract") or ""
    status = data.get("status","")
    published = data.get("published","")
    facets = srow.get("facets", [])
    ng911 = srow.get("ng911_use","")

    md = []
    md.append(f"# RFC {rfc}: {title}\n")
    meta = " ".join(t for t in [f"*{status}*".strip("*") and f"*{status}*", published] if t)

    if meta:
        md.append(meta + "\n")
    if facets:
        md.append('<div class="badges">' + " ".join(_badge(f) for f in facets) + "</div>\n")
    if abstract:
        md.append("**Abstract**: " + abstract + "\n")
    if ng911:
        md.append(f"**NG911 use**: {ng911}\n")

    # Canonical source links with brief descriptions
    u = urls_for_rfc(rfc)
    md.append("## Links\n")
    md.append("- [RFC Editor — Info page](%s)" % u["info"]) # stable metadata/obsoletes graph
    md.append("- [RFC Editor — RFC page](%s)" % u["rfc_editor"]) # canonical HTML landing
    md.append("- [RFC Editor — Raw text](%s)" % u["rfc_editor_txt"]) # plaintext (authoritative)
    md.append("- [IETF Datatracker — Document](%s)" % u["datatracker"]) # state, relations, history
    md.append("- [IETF Datatracker — HTML render](%s)\n" % u["datatracker_html"]) # convenient reading

    # ----- include ChatGPT summary if available -----
    sum_path = Path(f"summaries/rfc{rfc}.md")
    if sum_path.exists():
        raw = sum_path.read_text(encoding="utf-8")
        demoted = _demote_headings(raw, levels=1)
        md.append("## Summary (Generated with AI)\n\n")
        md.append(demoted.strip() + "\n")

    with mopen(f"rfc/{rfc}.md", "w") as f:
        f.write("\n".join(md))

