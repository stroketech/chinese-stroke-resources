/* Anonymous browser-only ordering of public directory entries. */
(() => {
  const KEY = "china-stroke.browse-preferences.v1";
  const TOPICS = new Map([
    ["survivor", ["rehab", "hospital", "benefits", "awareness", "prevention", "apps", "tech"]],
    ["caregiver", ["benefits", "rehab", "project", "tech", "hospital", "awareness"]],
    ["clinician", ["training", "research", "hospital", "rehab", "privacy", "prevention"]],
    ["researcher", ["research", "training", "privacy"]],
    ["builder", ["tech", "apps", "privacy", "project", "research"]],
  ]);
  function safeProfile(raw, provinces) {
    const value = raw && typeof raw === "object" ? raw : {};
    return {role: TOPICS.has(value.role) ? value.role : "",
      province: provinces.has(value.province) ? value.province : ""};
  }
  function score(entry, profile) {
    const topics = TOPICS.get(profile.role) || [];
    const interest = topics.indexOf(entry.category);
    const exact = Boolean(profile.province && entry.provinces.includes(profile.province));
    return (exact ? 100 : 0) + (interest < 0 ? 0 : 20 - interest)
      + (profile.province && !exact && interest >= 0 && entry.national ? 5 : 0);
  }
  function order(entries, profile) {
    if (!profile.role && !profile.province) return entries.slice();
    return entries.map((entry, i) => ({entry, i, score: score(entry, profile)}))
      .sort((a,b) => b.score - a.score || a.i - b.i).map(x => x.entry);
  }
  if (typeof module === "object" && module.exports) {module.exports = {safeProfile, order}; return;}
  const $ = id => document.getElementById(id);
  const panel = $("resource-preferences"), status = $("preference-status");
  const form = panel?.querySelector("form"), role = $("pref-role"), province = $("pref-province");
  const remember = $("pref-remember"), clear = $("pref-clear"), suggest = $("pref-suggest");
  const indicator = $("pref-active");
  const grid = document.querySelector(".source-grid");
  if (!panel || !status || !form || !role || !province || !remember || !clear || !grid) return;
  const options = new Set([...province.options].map(option => option.value));
  const initial = [...grid.children].map(el => ({el, category: el.dataset.prefCategory,
    provinces: (el.dataset.prefProvinces || "").split(" "), national: el.dataset.prefNational === "1"}));
  // A disabled or full storage area must not break browsing.
  function read(area) {
    try {return JSON.parse(window[area].getItem(KEY));}
    catch {return null;}
  }
  function write(area, value) {
    try {
      if (value === null) window[area].removeItem(KEY);
      else window[area].setItem(KEY, JSON.stringify(value));
      return true;
    } catch {return false;}
  }
  function arrange(profile) {
    const sorted = order(initial, profile);
    if (sorted.some(({el}, i) => grid.children[i] !== el)) {
      // Reorder the real nodes, not their CSS order: keyboard and screen reader order agree.
      const fragment = document.createDocumentFragment();
      for (const {el} of sorted) fragment.append(el);
      grid.append(fragment);
    }
  }
  const local = read("localStorage"), tab = read("sessionStorage");
  const saved = safeProfile(tab ?? local, options);
  role.value = saved.role;
  province.value = saved.province;
  remember.checked = Boolean(!tab && local && (saved.role || saved.province));
  function show(message = "") {
    const active = Boolean(role.value || province.value);
    if (indicator) indicator.hidden = !active;
    arrange(safeProfile({role:role.value, province:province.value}, options));
    status.textContent = [message, active ? status.dataset.ranked : ""].filter(Boolean).join(" ");
  }
  panel.hidden = false;
  show();
  function closePanel() {
    panel.open = false;
    panel.querySelector("summary").focus();
  }
  function reset() {
    const tabCleared = write("sessionStorage", null);
    const deviceCleared = write("localStorage", null);
    role.value = province.value = "";
    remember.checked = false;
    show(tabCleared && deviceCleared ? panel.dataset.cleared : panel.dataset.memory);
    closePanel();
  }
  form.addEventListener("submit", event => {
    event.preventDefault();
    const prefs = safeProfile({role: role.value, province: province.value}, options);
    if (!prefs.role && !prefs.province) return reset();
    const keep = remember.checked;
    let persisted = write("localStorage", keep ? prefs : null);
    const session = write("sessionStorage", keep && persisted ? null : prefs);
    const mode = keep && persisted && session ? panel.dataset.device
      : session && (keep || persisted) ? panel.dataset.tab : panel.dataset.memory;
    show(panel.dataset.saved + ". " + mode + ".");
    closePanel();
  });
  clear.addEventListener("click", reset);
  suggest?.addEventListener("click", () => {
    if (options.has(suggest.value)) province.value = suggest.value;
    province.focus();
  });
  panel.addEventListener("keydown", event => {
    if (event.key === "Escape" && panel.open) {
      event.preventDefault();
      closePanel();
    }
  });
})();
