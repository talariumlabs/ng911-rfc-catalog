# tools/cli.py (add a clean command)
import subprocess, typer, shutil
import json, time
from pathlib import Path
import re
from rich.console import Console
from rich.table import Table
from tools import fetcher, extractor, summarizer, validator
from tools.lib.log import info
from tools.lib.http import clear_cache
from tools.lib.settings import CACHE_DIR
from typing import List, Optional

app = typer.Typer(help="NG911 RFC Catalog CLI")

@app.command()
def derive():
    fetcher.refresh_all()
    extractor.extract_all()
    summarizer.summarize_all()
    validator.validate_all()

@app.command()
def build():
    subprocess.check_call(["mkdocs", "build", "--strict"])

@app.command()
def serve():
    subprocess.check_call(["mkdocs", "serve"])

@app.command()
def fetch():
    fetcher.refresh_all()

@app.command()
def clean(cache: bool = typer.Option(False, help="Clear HTTP cache"),
          derived: bool = typer.Option(True, help="Delete derived/*.json")):
    if cache:
        clear_cache(); info("HTTP cache cleared")
    if derived:
        shutil.rmtree("derived", ignore_errors=True)
        info("derived/ cleared")



@app.command("ls-cache")
def ls_cache(json_output: bool = typer.Option(False, help="Emit JSON instead of a table"),
             limit: int = typer.Option(0, help="Show only the first N entries (after sort by age, oldest first)")):
    now = time.time()
    rows = []
    for meta_p in Path(CACHE_DIR).glob("*.meta.json"):
        try:
            meta = json.loads(meta_p.read_text(encoding="utf-8"))
        except Exception:
            continue
        body_p = meta_p.with_suffix(".body")
        size = body_p.stat().st_size if body_p.exists() else 0
        age = int(now - int(meta.get("fetched_at", now)))
        rows.append({
            "age_s": age,
            "size": size,
            "status": meta.get("status_code"),
            "type": meta.get("content_type") or "",
            "url": meta.get("url") or "",
        })
    rows.sort(key=lambda r: r["age_s"])
    if limit > 0:
        rows = rows[:limit]
    if json_output:
        print(json.dumps(rows, indent=2))
        return
    def human_age(s: int) -> str:
        m, s = divmod(s, 60); h, m = divmod(m, 60); d, h = divmod(h, 24)
        return (f"{d}d " if d else "") + (f"{h}h " if h else "") + (f"{m}m " if m else "") + f"{s}s"
    table = Table("Age", "Size", "Status", "Type", "URL", expand=True)
    for r in rows:
        table.add_row(human_age(r["age_s"]), str(r["size"]), str(r["status"] or ""),
                      r["type"], r["url"])
    Console().print(table)

@app.command()
def summarize(
    rfc: Optional[List[str]] = typer.Option(
        None, "--rfc", "-r",
        help="RFC number(s). May be repeated (e.g., --rfc 4119 --rfc 6442) "
             "or comma-separated (e.g., --rfc 4119,6442,5986). If omitted, summarize all in seed."
    ),
    force: bool = typer.Option(False, help="Overwrite existing summaries"),
):
    def _parse_rfcs(values: Optional[List[str]]) -> List[int]:
        if not values:
            return []
        nums: List[int] = []
        for v in values:
            for tok in re.split(r"[,\s]+", v.strip()):
                if not tok:
                    continue
                if not tok.isdigit():
                    raise typer.BadParameter(f"Not an RFC number: {tok!r}")
                nums.append(int(tok))
        # de-dup, preserve order
        return list(dict.fromkeys(nums))

    rfcs = _parse_rfcs(rfc)
    if rfcs:
        for n in rfcs:
            summarizer.summarize_one(n, force=force)
    else:
        summarizer.summarize_all(force=force)

if __name__ == "__main__":
    app()


