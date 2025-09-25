from pathlib import Path
import json
from jsonschema import validate, Draft202012Validator
from tools.lib.log import info

def _load(path: str) -> dict | None:
    p = Path(path)
    return json.loads(p.read_text()) if p.exists() else None

def validate_all() -> None:
    seed_schema = _load("data/seed-index.schema.json")
    rfc_schema  = _load("derived/rfc.schema.json")
    if seed_schema:
        validate(json.loads(Path("data/seed-index.json").read_text()), seed_schema)
        info("seed-index.json ✓")
    else:
        info("seed-index.schema.json not found (skipping)")
    if rfc_schema:
        for p in Path("derived").glob("rfc*.json"):
            validate(json.loads(p.read_text()), rfc_schema)
        info("derived/*.json ✓")
    else:
        info("derived/rfc.schema.json not found (skipping)")
