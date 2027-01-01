// The generator resolves China midnight to epoch milliseconds. The browser
// only advances labels, even if a device clock later moves backwards.
(() => {
  const labels = document.querySelectorAll('[data-cutoff][data-ended]');
  let timer;
  function refresh() {
    clearTimeout(timer);
    const now = Date.now();
    let next = Infinity;
    for (const label of labels) {
      const end = Number(label.dataset.cutoff);
      if (!Number.isSafeInteger(end) || end <= 0) continue;
      if (now >= end) {
        if (label.textContent !== label.dataset.ended) label.textContent = label.dataset.ended;
      } else {
        next = Math.min(next, end);
      }
    }
    // Cap the delay for long policy periods and clock adjustments.
    if (next < Infinity) timer = setTimeout(refresh, Math.min(next - now, 3600000));
  }
  window.addEventListener('pageshow', refresh);
  document.addEventListener('visibilitychange', refresh);
  refresh();
})();
