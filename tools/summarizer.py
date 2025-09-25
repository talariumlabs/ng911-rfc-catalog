# tools/summarizer.py
from __future__ import annotations
import os, re, textwrap
from pathlib import Path
from typing import Iterable

from tools.lib.log import info, warn
from tools.lib.settings import SUMMARY_ENABLED, SUMMARY_MODEL
from tools.lib.rfceditor import load_rfc_text

# Optional dependency: works with openai>=1.0
try:
    from openai import OpenAI  # type: ignore
except Exception:  # pragma: no cover
    OpenAI = None  # type: ignore

SUM_OUT = Path("summaries")

# ------------------------------ small helpers ------------------------------

def _chunks(s: str, max_chars: int = 30000) -> Iterable[str]:
    """Yield ~max_chars chunks, trying to cut on blank lines."""
    if len(s) <= max_chars:
        yield s
        return
    start = 0
    while start < len(s):
        end = min(len(s), start + max_chars)
        cut = s.rfind("\n\n", start, end)
        if cut == -1 or cut <= start + 10000:  # fallback if long paragraph
            cut = end
        yield s[start:cut]
        start = cut


def _client():
    if not SUMMARY_ENABLED:
        raise RuntimeError("summarizer disabled: OPENAI_API_KEY or RFSITE_SUMMARY_ENABLED not set")
    if OpenAI is None:
        raise RuntimeError("openai package not installed; pip install openai>=1.0")
    # `OPENAI_API_KEY` is read by the SDK; settings.py already loaded .env
    return OpenAI()


_SYSTEM = (
    "You summarize IETF RFCs for NG911 implementers. "
    "Write concise, technically accurate Markdown with clear section headings. "
    "Do not quote long passages verbatim. Prefer bullet points and linkable terms."
)


def _summarize_chunk(model: str, rfc: int, title: str, text: str) -> str:
    client = _client()
    prompt = textwrap.dedent(
        f"""
        Summarize this portion of RFC {rfc} ("{title}") for NG911 implementers.
        Focus on: problem addressed, protocol roles, message/element definitions, and NG911 relevance.
        Output Markdown with top-level headings (use single '#') and bullet points where helpful.
        Text to summarize follows between <rfc-chunk> tags.
        <rfc-chunk>\n{text}\n</rfc-chunk>
        """
    ).strip()

    # Prefer Responses API if available, otherwise Chat Completions (both supported by SDK).
    try:
        resp = client.responses.create(model=model, input=prompt, temperature=0.2)  # type: ignore[attr-defined]
        md = getattr(resp, "output_text", None) or str(resp)
    except Exception:
        resp = client.chat.completions.create(  # type: ignore[attr-defined]
            model=model,
            messages=[{"role": "system", "content": _SYSTEM}, {"role": "user", "content": prompt}],
            temperature=0.2,
        )
        md = resp.choices[0].message.content  # type: ignore[index]
    return (md or "").strip()


def _merge_notes(model: str, rfc: int, title: str, partial_summaries: list[str]) -> str:
    client = _client()
    joined = "\n\n---\n\n".join(partial_summaries)
    prompt = textwrap.dedent(
        f"""
        You are combining partial summaries for RFC {rfc} ("{title}").
        Produce a single, cohesive Markdown summary aimed at NG911 implementers.
        Use top-level headings ('#') such as '# What this RFC does', '# How it works', '# Artifacts & Registries', '# NG911 applicability', '# Interop & pitfalls'.
        Keep it under ~600 words and avoid repetition.

        Partial notes follow:
        <notes>\n{joined}\n</notes>
        """
    ).strip()

    try:
        resp = client.responses.create(model=model, input=prompt, temperature=0.2)  # type: ignore[attr-defined]
        md = getattr(resp, "output_text", None) or str(resp)
    except Exception:
        resp = client.chat.completions.create(  # type: ignore[attr-defined]
            model=model,
            messages=[{"role": "system", "content": _SYSTEM}, {"role": "user", "content": prompt}],
            temperature=0.2,
        )
        md = resp.choices[0].message.content  # type: ignore[index]
    return (md or "").strip()


# ------------------------------ public API ------------------------------

def summarize_one(rfc: int, title: str = "", force: bool = False) -> Path | None:
    """Create/overwrite summaries/rfc{rfc}.md by calling the model.
    Returns the written Path, or None if skipped.
    """
    SUM_OUT.mkdir(parents=True, exist_ok=True)
    dest = SUM_OUT / f"rfc{rfc}.md"
    if dest.exists() and not force:
        info(f"summary exists → {dest}")
        return dest

    # Load full RFC text
    text = load_rfc_text(rfc)
    if not text.strip():
        warn(f"empty RFC text for {rfc}; skipping")
        return None

    model = SUMMARY_MODEL
    title = title or f"RFC {rfc}"

    # Heuristic: if very large, map-reduce; otherwise single-pass
    parts = list(_chunks(text, max_chars=28000))
    if len(parts) == 1:
        md = _summarize_chunk(model, rfc, title, parts[0])
    else:
        notes = [_summarize_chunk(model, rfc, title, p) for p in parts]
        md = _merge_notes(model, rfc, title, notes)

    dest.write_text(md + "\n", encoding="utf-8")
    info(f"summary written → {dest}")
    return dest


def summarize_all(force: bool = False) -> None:
    """Iterate over RFCs present in data/seed-index.json and write summaries.
    Skips existing summaries unless --force.
    """
    import json
    from pathlib import Path

    seed = json.loads(Path("data/seed-index.json").read_text(encoding="utf-8"))
    for row in seed:
        r = int(row["rfc"])
        t = row.get("title", "")
        try:
            summarize_one(r, title=t, force=force)
        except Exception as e:  # keep going on failures
            warn(f"summarize failed for RFC {r}: {type(e).__name__}: {e}")
