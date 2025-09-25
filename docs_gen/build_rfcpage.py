import json, glob, re
from pathlib import Path
from mkdocs_gen_files import open as mopen

seed = {int(x["rfc"]): x for x in json.loads(Path("data/seed-index.json").read_text("utf-8"))}

def badge(f):  # facet → CSS class
    m = {"Representation":"rep","Acquisition":"acq","Routing":"rte","Conveyance":"conv","Framework":"frm","Privacy":"priv"}
    return f'<span class="badge {m.get(f,"")}">{f}</span>'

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
    if meta: md.append(meta + "\n")
    if facets: md.append('<div class="badges">' + " ".join(badge(f) for f in facets) + "</div>\n")
    if abstract: md.append("**Abstract:**: " + abstract + "\n")
    if ng911: md.append(f"**NG911 use**: {ng911}\n")

    arts = data.get("artifacts", {})
    flat = sum((arts.get(k, []) for k in ["mime_types","sip_headers","xml_elems","urns","dhcp_options","dns_labels"]), [])
    if flat:
        md.append("**Artifacts.** " + ", ".join(sorted(set(flat))) + "\n")

    with mopen(f"rfc/{rfc}.md", "w") as f:
        f.write("\n".join(md))
