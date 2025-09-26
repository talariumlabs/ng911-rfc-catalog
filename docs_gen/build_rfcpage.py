import json, glob, re
from pathlib import Path
from mkdocs_gen_files import open as mopen
from tools.lib.urls import urls_for_rfc
from tools.lib.log import info

seed = {int(x["rfc"]): x for x in json.loads(Path("data/seed-index.json").read_text("utf-8"))}


seed = {int(x["rfc"]): x for x in json.loads(Path("data/seed-index.json").read_text("utf-8"))}

CATEGORY_CLASS = {
    "Representation": "rep", "Acquisition": "acq", "Routing": "rte",
    "Conveyance": "conv", "Framework": "frm", "Privacy": "priv",
}

def _badge(f):
    return f'<span class="badge {CATEGORY_CLASS.get(f, '')}">{f}</span>'

def _year(published: str) -> str:
    m = re.search(r"\b(19|20)\d{2}\b", published or "")
    return m.group(0) if m else ""

for path in sorted(glob.glob("derived/rfc*.json"), key=lambda p: int(Path(p).stem[3:])):
    data = json.loads(Path(path).read_text("utf-8"))
    rfc = data["rfc"]
    srow = seed.get(rfc, {})

    title = data.get("title")
    abstract = data.get("abstract") or ""
    status = data.get("status","")
    published = data.get("published","")
    categories = srow.get("categories", [])
    ng911 = srow.get("ng911_use","")

    md = []
    md.append(f"# RFC {rfc}: {title}\n")
    meta = " ".join(t for t in [f"*{status}*".strip("*") and f"*{status}*", published] if t)

    if meta:
        md.append(meta + "\n")
    if categories:
        md.append('<div class="badges">' + " ".join(_badge(f) for f in categories) + "</div>\n")
    if abstract:
        md.append("**Abstract**: " + abstract + "\n")
    #if ng911:
        #md.append(f"**NG911 use**: {ng911}\n")

    # Canonical source links with brief descriptions
    u = urls_for_rfc(rfc)
    md.append("## Links\n")
    md.append("- [RFC Editor — Info page](%s)" % u["info"]) # stable metadata/obsoletes graph
    md.append("- [RFC Editor — Document](%s)" % u["rfc_editor"]) # canonical HTML landing
    md.append("- [IETF Datatracker — Info page](%s)" % u["datatracker"]) # state, relations, history
    md.append("- [IETF Datatracker — HTML render](%s)\n" % u["datatracker_html"]) # convenient reading

        # Token estimate (renders under the title/meta)
    tokens = data.get("raw_text_tokens")
    chars = data.get("raw_text_chars")
    if isinstance(tokens, int) and tokens > 0:
        md.append(f'<div class="rfc-meta">Character count: {chars:,}</div>\n')
        md.append(f'<div class="rfc-meta">Token estimate (ChatGPT): {tokens:,}</div>\n')
    else:
        info("Something has gone terribly WRONG!")

    # ----- include ChatGPT summary if available -----
    sum_path = Path(f"summaries/rfc{rfc}.md")
    if sum_path.exists():
        raw = sum_path.read_text(encoding="utf-8")
        demoted = _demote_headings(raw, levels=1)
        md.append("## Summary (Generated with AI)\n\n")
        md.append(demoted.strip() + "\n")

        # ----- include ChatGPT summary if available -----
    sum_path = Path(f"summaries/rfc{rfc}.json")
    if sum_path.exists():
        info(f"Inserting summary data for RFC{rfc}: {sum_path}")

        raw = sum_path.read_text(encoding="utf-8").strip()

        # Parse tolerant JSON (handles accidental code fences)
        def _parse_json(s: str) -> dict:
            s = s.strip()
            # strip fenced blocks if present
            if s.startswith("```"):
                s = re.sub(r"^```(?:json)?\s*", "", s)
                s = re.sub(r"\s*```$", "", s)
                # grab outermost braces if there’s any leading/trailing noise
            i, j = s.find("{"), s.rfind("}")
            if i != -1 and j != -1 and j > i:
                s = s[i:j+1]
            return json.loads(s)
        try:
            obj = _parse_json(raw)
        except Exception:
            obj = None

        if obj:
            md.append("## Summary (Generated with AI)\n\n")
            fields = [
                ("summary_tagline", "Summary tagline"),
                ("problems",       "Problems"),
                ("contributions",  "Contributions"),
                ("ng911_stage",    "NG911 stage"),
            ]
        for key, label in fields:
            val = (obj.get(key) or "").strip()
            if val:
                md.append(f"### {label}\n\n{val}\n\n")

    with mopen(f"rfc/{rfc}.md", "w") as f:
        f.write("\n".join(md))

