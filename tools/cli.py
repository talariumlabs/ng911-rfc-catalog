import typer
from tools import fetcher, extractor, summarizer, validator
import subprocess

app = typer.Typer(help="NG911 RFC site tools")

@app.command()
def derive():
    fetcher.refresh_all()
    extractor.extract_all()
    summarizer.summarize_all()
    validator.validate_all()

@app.command()
def build():
    #subprocess.check_call(["mkdocs", "build", "--strict"])
    subprocess.check_call(["mkdocs", "build"])

@app.command()
def serve():
    subprocess.check_call(["mkdocs", "serve"])

@app.command()
def fetch(): fetcher.refresh_all()  # convenience

if __name__ == "__main__":
    app()
