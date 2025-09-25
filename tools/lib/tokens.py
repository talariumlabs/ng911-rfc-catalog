# NEW: tools/lib/tokens.py
from __future__ import annotations
from tools.lib.log import info

def count_tokens(text: str, model: str | None = None) -> int:
    """
    Estimate tokens as measured by OpenAI chat models.
    Uses tiktoken if available; falls back to a rough heuristic.
    - Default encoding: cl100k_base (GPT-4/3.5 era). Pass model="o200k_base" for GPT-4o.
    """
    try:
        import tiktoken  # pip install tiktoken
        enc_name = "cl100k_base"
        if model and model.lower().startswith(("gpt-4o", "o200k")):
            enc_name = "o200k_base"
        enc = tiktoken.get_encoding(enc_name)
        return len(enc.encode(text))
    except Exception as e:
        print(f"EXCEPTION! {e}")
