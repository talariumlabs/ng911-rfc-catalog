# NG911 RFC Catalog

This site organizes Internet standards that matter for Next Generation 9‑1‑1 (NG911). You’ll find each RFC summarized with: what problem it solves, how it works on the wire, where it sits in an NG911 call flow, and the concrete artifacts it defines (e.g., SIP headers, MIME types, URNs, DHCP options, XML elements).

## How to use this catalog

1. Use the search box to find an RFC by number or title.
2. Browse generated pages under **RFCs** (e.g., [RFC 6442](rfc/6442/)).
3. On each RFC page, look for **Artifacts** and **NG911 use** for quick implementation guidance.

> Pages are generated at build time from JSON in `derived/`. If a page looks sparse, run `rfcsite derive` and rebuild.

## Scope and facets

We focus on emergency‑calling and emergency‑routing standards, not generic SIP. Facets used throughout the site:

- **Representation** — PIDF‑LO / civic / geodetic formats.
- **Acquisition** — device ↔ LIS protocols (HELD, discovery).
- **Routing** — LoST, service URNs, boundary maintenance.
- **Conveyance** — SIP geolocation and additional data.
- **Framework** — ECRIT framework / BCP documentation.
- **Privacy** — GEOPRIV privacy architecture.

## Data provenance

All facts come from the IETF Datatracker, the RFC Editor, and IANA protocol registries. We summarize and link back to the canonical sources.
