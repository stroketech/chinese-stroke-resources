(() => {
  const filters = document.querySelector('.filters');
  const query = document.querySelector('#query');
  const category = document.querySelector('#category');
  const reset = document.querySelector('#reset');
  const count = document.querySelector('#count');
  const empty = document.querySelector('#empty');
  const normalize = text => text.normalize('NFKC').toLowerCase();
  const aliases = [
    ['中风', '卒中', '脑卒中', 'stroke'],
    ['失语', 'aphasia'], ['吞咽困难', 'dysphagia'],
    ['康复', 'rehab', 'rehabilitation'], ['深圳', 'shenzhen'],
    ['北京', 'beijing'], ['上海', 'shanghai'], ['广州', 'guangzhou']
  ];
  const cards = [...document.querySelectorAll('.source')].map(el => ({el, text:normalize(el.dataset.query)}));
  function apply(){
    const words = normalize(query.value).trim().split(/\s+/u).filter(Boolean);
    let visible = 0;
    for (const {el,text} of cards) {
      const matches = words.every(word => (aliases.find(group => group.includes(word)) || [word]).some(term => text.includes(term)));
      el.hidden = !(matches && (!category.value || el.dataset.category === category.value));
      if (!el.hidden) visible++;
    }
    count.textContent = visible + ' ' + count.dataset.of;
    empty.hidden = visible !== 0;
  }
  filters.hidden = false;
  query.addEventListener('input', apply);
  category.addEventListener('change', apply);
  reset.addEventListener('click', () => {query.value='';category.value='';apply();query.focus();});
  // No query transmission, persistence, URL parameters, model calls or analytics.
})();
