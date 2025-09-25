# NG911 RFC Catalog — Developer Guide

**What this is.** A repo‑centric, Python‑only project that indexes NG911‑relevant RFCs, generates concise implementation‑oriented summaries, and renders a searchable website with MkDocs.

**Why it exists.** Implementers shouldn’t hunt across ECRIT/GEOPRIV/SIPCORE to find the right spec; this site organizes them by role (representation, acquisition, routing, conveyance, framework, privacy) and links the concrete on‑the‑wire artifacts.

---

## Quick start (TL;DR)

```bash
# 1) Clone & enter
git clone https://github.com/<you>/ng911-rfcsite.git
cd ng911-rfcsite

# 2) Create a Python 3.11+ venv and install
python3 -m venv .venv && source .venv/bin/activate
pip install -U pip
pip install -e .

# 3) Generate derived data, then build & preview the site
rfcsite derive
rfcsite serve   # opens MkDocs dev server on http://127.0.0.1:8000
```

> **No Node, no Poetry.** Everything runs with standard Python + MkDocs.

---

## First principles

1. **Content is data.** Humans edit a small **seed index** (`data/seed-index.json`), which lists in‑scope RFCs and their facet tags. Everything else is **derived** by scripts into `derived/`.
2. **Single command surface.** A Python CLI (`rfcsite`) orchestrates fetch → extract → summarize → validate → build.
3. **Reproducible builds.** CI re‑derives data and builds pages; nothing hand‑edits `derived/`.

**Term definitions (one liners).**

* **Seed index**: hand‑curated list of relevant RFCs with minimal metadata and facet tags.
* **Derived data**: machine‑generated facts (status, updates), extracted artifacts, and LLM summaries.
* **Artifact**: a named on‑wire item (e.g., SIP header, MIME type, URN label, DHCP option, XML element/namespace).

---

## Repository layout

```
.
├─ data/
│  ├─ seed-index.json            # human‑edited catalog
│  └─ seed-index.schema.json     # schema for the seed
├─ derived/                      # machine‑generated JSON (do not edit)
│  └─ rfcNNNN.json
├─ tools/                        # Python package (the CLI + helpers)
│  ├─ __init__.py
│  ├─ cli.py                     # rfcsite entrypoint (Typer)
│  ├─ fetcher.py                 # Datatracker/RFC Editor/IANA pulls
│  ├─ extractor.py               # RFC section/artefact extraction
│  ├─ summarizer.py              # LLM summaries (optional; gated by env)
│  ├─ validator.py               # jsonschema + guardrails
│  └─ render_hooks.py            # helpers for docs generation
├─ docs/                         # hand‑written pages for MkDocs
│  ├─ index.md
│  ├─ about.md
│  └─ assets/
│     ├─ styles.css
│     └─ catalog.js              # tiny client‑side filter; vendored
├─ docs_gen/
│  └─ build_catalog.py           # JSON → Markdown at build time
├─ mkdocs.yml                    # site config
├─ pyproject.toml                # Python package + CLI definitions
└─ .github/workflows/            # CI: validate, preview, deploy, refresh
   ├─ pr.yml
   ├─ deploy.yml
   └─ refresh.yml
```

---

## Requirements

* **Python**: 3.11 or newer.
* **Git**: for cloning and CI.
* **MkDocs**: installed via Python dependencies (no Node/npm).

Optional for summaries: an LLM provider key (e.g., `OPENAI_API_KEY`).

---

## Installation

### Option A: Local virtualenv (recommended)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -U pip
pip install -e .
```

### Option B: pipx (isolated user install)

```bash
pipx install -e .
```

**Upgrade deps later**

```bash
pip install -U -e .
```

---

## The `rfcsite` CLI

**`rfcsite derive`** — end‑to‑end derivation (fetch → extract → summarize → validate).
**`rfcsite validate`** — schema/guardrail checks only.
**`rfcsite build`** — build static site (`mkdocs build --strict`).
**`rfcsite serve`** — live‑reload preview (`mkdocs serve`).
**`rfcsite fetch`** — metadata pulls only (no LLM).
**`rfcsite summarize`** — (optional) run LLM summarization pass.
**`rfcsite clean`** — remove cached HTTP responses and regenerate.

Example:

```bash
# Fast iteration without LLM
rfcsite fetch && rfcsite validate && rfcsite serve
```

Environment toggles:

* `RFSITE_CACHE_DIR` — where HTTP responses are cached (ETag/Last‑Modified aware).
* `RFSITE_TIMEOUT` — HTTP timeout (seconds).
* `OPENAI_API_KEY` / `RFSITE_SUMMARY_MODEL` — enable and configure summarization.
* `RFSITE_SUMMARY_DISABLE=1` — force summaries off in CI.

---

## Data model (what lives where)

**Seed (human‑owned).**

* `data/seed-index.json` — one object per RFC with: `rfc`, `title`, `wg`, `facets`, `priority`, `urls`, `ng911_use`.

**Derived (machine‑owned).**

* `derived/rfcNNNN.json` — canonical fields: `status`, `stream`, `published`, `updated_by/obsoletes`, `abstract`, `sections_used`, `artifacts` (MIME types, SIP headers, XML elems, URNs, DHCP options, DNS labels), optional `iana_registries`, `references`, `summary` (problem/mechanism/artifacts/ng911_use/gotchas), `provenance` (source URLs, model, prompt version, input hash), `validation` (schema_ok, guardrails), `last_checked`.

**Schemas.**

* `data/seed-index.schema.json` and `derived/rfc.schema.json` enforce contracts; CI validates both.

---

## How to add or update RFCs

1. **Edit the seed.** Add an entry to `data/seed-index.json` (facet tags ≤ 3; keep scope NG911‑relevant).
2. **Derive.** Run `rfcsite derive`. This pulls metadata, extracts sections/artifacts, drafts summaries, and validates output.
3. **Review.** Inspect diffs in `derived/`; commit only if they look correct. Summaries carry `provenance` fields.
4. **Build.** `rfcsite build` and open `site/` or run `rfcsite serve`.
5. **Submit.** Open a PR; CI will rebuild and attach a preview.

---

## Rendering the site

* **MkDocs** is configured in `mkdocs.yml` (Material theme).
* **Programmatic pages**: `docs_gen/build_catalog.py` generates one Markdown page per RFC from `derived/*.json` during the MkDocs build.
* **UI**: a tiny `docs/assets/catalog.js` enables client‑side filtering/sorting by facets, WG, status, year.

Local build:

```bash
rfcsite build          # outputs to site/
rfcsite serve          # live preview
```

---

## Continuous Integration (GitHub Actions)

* **PR validation (`.github/workflows/pr.yml`)**: run `derive → validate → mkdocs build`; upload a preview artifact.
* **Deploy (`deploy.yml`)**: on merge to `main`, re‑derive and publish to GitHub Pages.
* **Refresh (`refresh.yml`)**: scheduled job (e.g., daily) re‑fetches Datatracker/IANA; if metadata or registries changed, it opens an automated PR updating `derived/`.

All workflows use Python 3.11 and `pip install -e .`.

---

## The tools (what each module does)

* **`tools/fetcher.py`** — pulls authoritative metadata from IETF Datatracker & RFC Editor; fetches IANA registry XML/CSV and joins artifact references to RFCs; caches with ETag revalidation.
* **`tools/extractor.py`** — extracts structured sections (prefer RFCXML; fallback to HTML/TXT) and parses IANA Considerations / Security Considerations; discovers artifacts (MIME types, SIP headers, URNs, DHCP options, XML namespaces, DNS labels).
* **`tools/summarizer.py`** — optional LLM pass that emits strict JSON summaries; records model, prompt version, and input hashes for reproducibility.
* **`tools/validator.py`** — validates JSON against schemas; applies guardrails (required terms per facet, no unknown headers/URNs, working links); fails on drift or hallucinations.
* **`tools/render_hooks.py`** — helpers used by `docs_gen/build_catalog.py` to format badges, cross‑links, and artifact lists.

---

## Configuration & secrets

Create a `.env` (optional) or set environment variables in your shell/CI:

```bash
# Network
export RFSITE_CACHE_DIR=.cache/http
export RFSITE_TIMEOUT=20

# Summaries (optional)
export OPENAI_API_KEY=sk-...
export RFSITE_SUMMARY_MODEL=gpt-5-thinking-2025-09
```

> By default, summaries are disabled if no API key is present. You can always run `fetch`/`validate`/`build` without LLMs.

---

## Troubleshooting

* **No XML for an older RFC**: extractor will automatically fall back to Datatracker HTML, then TXT.
* **CI rate‑limited**: increase cache TTL and ensure `If-None-Match`/`If-Modified-Since` are respected; re‑run with `RFSITE_TIMEOUT=30`.
* **Validation fails (unknown artifact)**: check the RFC’s IANA section; if the name isn’t in a known registry, add an allow‑list entry with a comment and link.
* **MkDocs build fails**: run `rfcsite validate` first; builds are `--strict` and will stop on schema errors.

---

## Optional: Makefile shortcuts

If you like short commands, add this minimal `Makefile`:

```make
.PHONY: derive build serve validate
derive: ; rfcsite derive
validate: ; rfcsite validate
build: ; rfcsite build
serve: ; rfcsite serve
```

Then:

```bash
make derive && make serve
```

---

## Contributing

* Keep the seed index tight: NG911‑specific or directly supporting emergency location/routing.
* Prefer small PRs: one feature or a handful of RFCs per PR.
* All summaries require human review before publication; use the PR template checklist.

---

## Glossary

* **Facet** — a functional role in the NG911 pipeline used to filter/group RFCs (Representation, Acquisition, Routing, Conveyance, Framework, Privacy).
* **Seed index** — initial hand‑curated list of in‑scope RFCs with minimal metadata and facet tags.
* **Derived data** — machine‑generated facts and summaries produced from canonical sources.
* **Artifact** — a concrete, named on‑wire identifier (e.g., `Geolocation` SIP header, `application/pidf+xml`, `urn:service:sos.*`, DHCP Civic option, XML namespace/element).
* **IANA registry** — the official database of protocol parameters; RFCs create/update entries here via IANA Considerations.

---

**License & acknowledgments.** RFC metadata and registry data are used under the respective IETF/IANA terms; do not republish full RFC content. This repo contains only derived facts, short summaries, and links to the canonical sources.
