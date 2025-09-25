from tools.lib.log import info
from tools.lib.settings import SUMMARY_ENABLED

def summarize_all() -> None:
    if not SUMMARY_ENABLED:
        info("summarizer: disabled (no OPENAI_API_KEY). Skipping.")
        return
    # Next step: read derived/*, compute summaries, write back with provenance.
    info("summarizer: stub (model call not implemented yet).")
