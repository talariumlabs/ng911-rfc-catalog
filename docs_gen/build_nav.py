# docs_gen/build_nav.py
import glob
from pathlib import Path
from mkdocs_gen_files import Nav, open as mopen
import json

nav = Nav()
nav["Home"] = "catalog.md"
nav["About"] = "about.md"

# Bucket RFC pages by hundreds under "RFCs"
#for path in sorted(glob.glob("rfc/*.md"), key=lambda p: int(Path(p).stem)):
#    r = int(Path(path).stem)
#    bucket_lo = (r // 100) * 100
#    bucket_hi = bucket_lo + 99
#    bucket = f"{bucket_lo:04d}–{bucket_hi:04d}"
#    nav["RFCs"][bucket][f"RFC {r}"] = path

seed = json.loads(Path("data/seed-index.json").read_text(encoding="utf-8"))
facet_to_rfcs = {}
for row in seed:
    for f in row.get("facets", []):
        facet_to_rfcs.setdefault(f, []).append(int(row["rfc"]))

for facet, rfcs in sorted(facet_to_rfcs.items()):
    for r in sorted(rfcs):
        nav["RFCs by Facet", facet, f"RFC {r}"] = f"rfc/{r}.md"

# Emit a literate nav file that the plugin will read
with mopen("SUMMARY.md", "w") as f:
    f.writelines(nav.build_literate_nav())

