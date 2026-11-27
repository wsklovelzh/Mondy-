const entries = [...document.querySelectorAll('.entry')];
const search = document.querySelector('#search');
const tagSelect = document.querySelector('#tag-select');
const tabs = [...document.querySelectorAll('[data-kind-filter]')];
let kind = '全部';

function filter() {
  const query = search.value.trim().toLocaleLowerCase();
  const tag = tagSelect.value;
  let count = 0;
  for (const entry of entries) {
    const matches = (kind === '全部' || entry.dataset.kind === kind)
      && (!tag || JSON.parse(entry.dataset.tags).includes(tag))
      && (!query || entry.dataset.search.includes(query));
    entry.hidden = !matches;
    if (matches) count++;
  }
  document.querySelector('#result-count').textContent = `共 ${count} 篇记录`;
  document.querySelector('#empty-state').hidden = count > 0;
  document.querySelector('#reset-filters').hidden = !query && !tag && kind === '全部';
  tabs.forEach(tab => tab.setAttribute('aria-pressed', String(tab.dataset.kindFilter === kind)));
}

function reset() {
  kind = '全部';
  search.value = '';
  tagSelect.value = '';
  filter();
}

if (search) {
  search.addEventListener('input', filter);
  tagSelect.addEventListener('change', filter);
  tabs.forEach(tab => tab.addEventListener('click', () => {
    kind = tab.dataset.kindFilter;
    filter();
  }));
  document.querySelector('#reset-filters').addEventListener('click', reset);
  document.querySelector('#empty-reset').addEventListener('click', reset);
}
