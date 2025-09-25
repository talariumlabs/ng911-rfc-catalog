import json, glob, os
from mkdocs_gen_files import open as mopen

for path in sorted(glob.glob("derived/rfc*.json")):
    data = json.load(open(path))
    rfc = data["rfc"]; title = data.get("summary", {}).get("ng911_use","")
    md_path = f"rfc/{rfc}.md"
    with mopen(md_path, "w") as f:
        f.write(f"# RFC {rfc}\n\n")
        f.write(f"**Status:** {data['status']}  \n")
        f.write(f"**Published:** {data['published']}\n\n")
        if "summary" in data:
            s = data["summary"]
            f.write(f"**Problem.** {s['problem']}\n\n")
            f.write(f"**Mechanism.** {s['mechanism']}\n\n")
            f.write(f"**NG911 use.** {s['ng911_use']}\n\n")
        arts = data.get("artifacts", {})
        if any(arts.values()):
            f.write("**Artifacts.** " + ", ".join(sum(arts.values(), [])) + "\n")
