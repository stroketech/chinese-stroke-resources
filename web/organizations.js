(() => {
  const controls = document.getElementById("org-filters");
  const status = document.getElementById("org-count");
  const cards = [...document.querySelectorAll(".org-record")];
  const [query, province, kind, service] = ["query","province","kind","service"].map(k => document.getElementById("org-"+k));
  const norm = s => s.normalize("NFKC").toLocaleLowerCase().trim();
  const label = document.documentElement.lang === "en" ? "directory records" : "条目录记录";
  function filter() {
    const terms = norm(query.value).split(/\s+/).filter(Boolean);
    let n = 0;
    for (const card of cards) {
      const d = card.dataset;
      const visible = terms.every(x => norm(d.search).includes(x)) &&
        (!province.value || d.province.split(" ").includes(province.value)) &&
        (!kind.value || d.kind === kind.value) &&
        (!service.value || d.service.split(" ").includes(service.value));
      card.hidden = !visible;
      if (visible) n += 1;
    }
    status.textContent = n ? n+" "+label : status.dataset.empty;
  }
  controls.hidden = false;
  controls.addEventListener("input",filter);
  controls.addEventListener("change",filter);
})();
