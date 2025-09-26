# docs_gen/build_nav.py
import glob
from pathlib import Path
from mkdocs_gen_files import Nav, open as mopen
import json
from tools.lib.categories import CATEGORIES
from tools.lib.log import info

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

category_to_rfcs: dict[str, list[int]] = {f: [] for f in CATEGORIES}
unknown_categories = set() # Encountered categories not in the predefined list of CATEGORIES
for row in seed:
    r = int(row["rfc"])
    for f in row.get("categories", []):
        if f in category_to_rfcs:
            category_to_rfcs[f].append(r)
        else:
            unknown_categories.add(f) # Track unexpected categories

if unknown_categories:
    raise ValueError(
        f"Unknown category(s) in seed-index.json: {', '.join(sorted(unknown))}. "
        f"Allowed categories: {CATEGORIES}"
    )

for category in CATEGORIES:
    for r in sorted(set(category_to_rfcs[category])):
        nav["RFCs by Category", category, f"RFC {r}"] = f"rfc/{r}.md"

# Emit a literate nav file that the plugin will read
with mopen("SUMMARY.md", "w") as f:
    f.writelines(nav.build_literate_nav())

