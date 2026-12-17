/* Read-only local filtering for the static bilingual directory. */
(() => {
  const $ = id => document.getElementById(id);
  const controls = $("org-filters"), status = $("org-count"), query = $("org-query");
  const chips = $("org-chips"), empty = $("org-empty"), reset = $("org-reset"), emptyReset = $("org-empty-reset"), advanced = $("org-more");
  const search = window.ChinaStrokeSearch;
  if (!controls || !status || !query || !chips || !empty || !reset || !emptyReset || !advanced || !search) return;
  const facets = [...controls.querySelectorAll("select[data-facet]")];
  const cards = [...document.querySelectorAll(".org-record")].map(el => ({el, terms:el.dataset.search,
    tags:new Map(facets.map(field => [field.dataset.facet, (el.dataset[field.dataset.facet] || "").split(" ")]))}));
  let composing = false, chipState = "";
  function renderChips(selected) {
    const state = JSON.stringify(selected.map(field => [field.id, field.value]));
    if (chipState === state) return;
    chipState = state;
    chips.replaceChildren(...selected.map(field => {
      const btn = document.createElement("button");
      btn.type = "button";
      const name = field.selectedOptions[0].textContent;
      btn.textContent = name + " ×";
      btn.setAttribute("aria-label", chips.dataset.remove + " " + name);
      btn.addEventListener("click", () => {
        field.value = "";
        if (advanced.contains(field)) advanced.open = true;
        apply();
        field.focus();
      });
      return btn;
    }));
    chips.hidden = selected.length === 0;
  }
  function apply() {
    const selected = facets.filter(field => field.value);
    let n = 0;
    for (const {el, terms, tags} of cards) {
      const visible = selected.every(field => tags.get(field.dataset.facet).includes(field.value))
        && search.matches(terms, query.value);
      el.hidden = !visible;
      if (visible) n++;
    }
    const label = status.dataset.results.replace("{shown}", n).replace("{total}", cards.length);
    if (status.textContent !== label) status.textContent = label;
    empty.hidden = n !== 0 || cards.length === 0;
    renderChips(selected);
  }
  function clear() {
    composing = false;
    query.value = "";
    for (const field of facets) field.value = "";
    if (advanced.contains(document.activeElement)) query.focus();
    advanced.open = false;
    apply();
    query.focus();
  }
  controls.hidden = false;
  query.addEventListener("compositionstart", () => { composing = true; });
  query.addEventListener("compositionend", () => { composing = false; apply(); });
  query.addEventListener("input", event => { if (!composing && !event.isComposing) apply(); });
  for (const field of facets) field.addEventListener("change", apply);
  reset.addEventListener("click", clear);
  emptyReset.addEventListener("click", clear);
  apply();
})();
