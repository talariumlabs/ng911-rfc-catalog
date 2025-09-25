# tools/cli.py (add a clean command)
import subprocess, typer, shutil
from tools import fetcher, extractor, summarizer, validator
from tools.lib.log import info
from tools.lib.http import clear_cache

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

if __name__ == "__main__":
    app()
