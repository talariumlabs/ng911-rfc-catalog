# tools/summarizer.py — send the *entire* RFC text to a stored prompt and write Markdown
from __future__ import annotations
from pathlib import Path
import json

from tools.lib.log import info, warn
from tools.lib.settings import SUMMARY_ENABLED
from tools.lib.rfceditor import load_rfc_text
from openai import OpenAI

# Stored prompt (system prompt you created for this project)
PROMPT_ID = "pmpt_68d5c6c110f48194826b073ebec999320b72462fad6819ba"
PROMPT_VERSION = "1"

SUM_OUT = Path("summaries")


def _client() -> OpenAI:
    if not SUMMARY_ENABLED:
        raise RuntimeError("summarizer disabled: set OPENAI_API_KEY and RFSITE_SUMMARY_ENABLED=1 in your environment")
    return OpenAI()


def summarize_one(rfc: int, *, force: bool = False) -> Path | None:
    """Create/overwrite `summaries/rfc{rfc}.md` by sending ONLY the raw RFC text to the stored prompt."""
    SUM_OUT.mkdir(parents=True, exist_ok=True)
    dest = SUM_OUT / f"rfc{rfc}.json"
    if dest.exists() and not force:
        info(f"summary exists → {dest}")
        return dest

    # Load raw RFC plaintext from RFC Editor (.txt); HTTP layer provides caching.
    text = load_rfc_text(rfc)
    if not text.strip():
        warn(f"empty RFC text for {rfc}; skipping")
        return None

    client = _client()

    # Send the entire text as the only input; the stored prompt supplies all instructions.
    resp = client.responses.create(
        prompt={"id": PROMPT_ID, "version": PROMPT_VERSION},
        input=text,
    )

    # Prefer the convenience attribute; fall back to a safe extraction.
    md = getattr(resp, "output_text", None)
    if not md:
        try:
            # Minimal extraction without depending on SDK internals
            md = json.dumps(resp, ensure_ascii=False)
        except Exception:
            md = str(resp)

    dest.write_text((md or "").strip() + "\n", encoding="utf-8")
    info(f"summary written → {dest}")
    return dest



def summarize_all(*, force: bool = False) -> None:
    """Iterate seed index and summarize each RFC (skips existing files unless force=True)."""
    seed = json.loads(Path("data/seed-index.json").read_text(encoding="utf-8"))
    for row in seed:
        r = int(row["rfc"])
        try:
            summarize_one(r, force=force)
        except Exception as e:
            warn(f"summarize failed for RFC {r}: {type(e).__name__}: {e}")
