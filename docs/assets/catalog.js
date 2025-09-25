// docs/assets/catalog.js
// Tiny, dependency-free helper for filtering RFC cards on the catalog page.
// Expects:
//  - a container with id="catalog"
//  - an input with id="catalog-search" (optional)
//  - a select with id="catalog-facet"   (optional)
// Each RFC card should have data attributes:
//  - data-title="RFC 6442 — Location Conveyance for SIP"
//  - data-rfc="6442"
//  - data-facets="Representation,Conveyance"  (comma-separated)

(function () {
  const $ = document.querySelector.bind(document);
  const $$ = (sel) => Array.from(document.querySelectorAll(sel));

  const root = $("#catalog");
  if (!root) return; // Only run on pages that include a catalog

  const searchEl = $("#catalog-search");
  const facetEl = $("#catalog-facet");

  function matches(el, term, facetVal) {
    const title = (el.getAttribute("data-title") || "").toLowerCase();
    const num = (el.getAttribute("data-rfc") || "").toLowerCase();
    const facets = (el.getAttribute("data-facets") || "")
      .split(",")
      .map((s) => s.trim());

    const termOk =
      !term ||
      title.includes(term) ||
      num.includes(term) ||
      // Allow "rfc6442" or "6442" style queries:
      ("rfc" + num).includes(term.replace(/\s+/g, ""));

    const facetOk = !facetVal || facets.includes(facetVal);

    return termOk && facetOk;
  }

  function applyFilters() {
    const term = (searchEl && searchEl.value.trim().toLowerCase()) || "";
    const facetVal = (facetEl && facetEl.value) || "";

    $$("#catalog .rfc-card").forEach((card) => {
      card.style.display = matches(card, term, facetVal) ? "" : "none";
    });
  }

  // Wire up events (if the controls exist)
  if (searchEl) searchEl.addEventListener("input", applyFilters);
  if (facetEl) facetEl.addEventListener("change", applyFilters);

  // Initial render
  applyFilters();
})();
