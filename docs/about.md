# About this project

**Goal.** Make NG911‑relevant RFCs discoverable and actionable for implementers.

**Stack.** Python only: a small CLI (`rfcsite`) derives machine‑readable facts and summaries; MkDocs renders the site.

**Data model.**

- **Seed index** (`data/seed-index.json`): human‑maintained list of in‑scope RFCs with facet tags and a one‑line NG911 use note.
- **Derived records** (`derived/rfcNNNN.json`): generated facts (status, dates, updates), extracted artifacts, and a short summary with provenance.

**Canonical sources.**

- IETF Datatracker — document metadata and relations.
- RFC Editor — canonical RFCs and info pages.
- IANA Protocol Registries — registered artifacts and their RFC references.

**Contributing.** Submit a PR adding or correcting entries in the seed index, or improving summaries. The build will validate JSON schemas and link integrity. See `README.md` for details.

**Licensing note.** We include short summaries and derived facts only, and link to canonical text. Respect the IETF Trust and IANA terms for reuse.
