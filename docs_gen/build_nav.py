# docs_gen/build_nav.py
import glob
from pathlib import Path
from mkdocs_gen_files import Nav, open as mopen
import json
from tools.lib.categories import FACETS

nav = Nav()
nav["Home"] = "index.md"
nav["Browse All"] = "catalog.md"

# Bucket RFC pages by hundreds under "RFCs"
#for path in sorted(glob.glob("rfc/*.md"), key=lambda p: int(Path(p).stem)):
#    r = int(Path(path).stem)
#    bucket_lo = (r // 100) * 100
#    bucket_hi = bucket_lo + 99
#    bucket = f"{bucket_lo:04d}–{bucket_hi:04d}"
#    nav["RFCs"][bucket][f"RFC {r}"] = path

seed = json.loads(Path("data/seed-index.json").read_text(encoding="utf-8"))

facet_to_rfcs: dict[str, list[int]] = {f: [] for f in FACETS}
unknown_facets = set() # Encountered facets not in the predefined list of FACETS
for row in seed:
    r = int(row["rfc"])
    for f in row.get("facets", []):
        if f in facet_to_rfcs:
            facet_to_rfcs[f].append(r)
        else:
            unknown_facets.add(f) # Track unexpected facets

if unknown_facets:
    raise ValueError(
        f"Unknown facet(s) in seed-index.json: {', '.join(sorted(unknown))}. "
        f"Allowed facets: {FACETS}"
    )

for facet in FACETS:
    for r in sorted(set(facet_to_rfcs[facet])):
        nav["RFCs by Category", facet, f"RFC {r}"] = f"rfc/{r}.md"

# Emit a literate nav file that the plugin will read
with mopen("SUMMARY.md", "w") as f:
    f.writelines(nav.build_literate_nav())

