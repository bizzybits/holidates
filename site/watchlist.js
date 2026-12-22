const tabs = [...document.querySelectorAll('[role=tab]')];
function selectTab(tab) {
  for (const item of tabs) {
    const selected = item === tab;
    item.setAttribute('aria-selected', selected);
    item.tabIndex = selected ? 0 : -1;
    document.getElementById(item.getAttribute('aria-controls')).hidden = !selected;
  }
  tab.focus();
}
tabs.forEach((tab, index) => {
  tab.onclick = () => selectTab(tab);
  tab.onkeydown = event => {
    const next = {Home:0, End:1, ArrowRight:1-index, ArrowLeft:1-index}[event.key];
    if (typeof next === 'number') {
      event.preventDefault();
      selectTab(tabs[next]);
    }
  };
});

const storageKey = 'holidates.additions.v1';
const message = document.getElementById('status');
const form = document.getElementById('movie');
const modal = form.closest('dialog');
const download = document.getElementById('csv');
const additions = [];
for (const kind of kinds) form.elements.kind.add(new Option(kind, kind));
function movieLink(movie) {
  const direct = /^https:\/\/(?:www\.)?imdb\.com\/title\/tt\d+\/?$/.test(movie.u);
  const href = direct ? movie.u : 'https://www.imdb.com/find/?q=' + encodeURIComponent(movie.t) + '&s=tt';
  return `<a href="${esc(href)}" target="_blank" rel="noopener noreferrer">${direct ? 'IMDb' : 'Search'} ↗</a>`;
}

const localAdd = document.getElementById('localAdd');
const formUrl = window.HOLIDATES_FORM_URL || '';
if (/^https:\/\/airtable\.com\/(?:app\w+\/pag\w+\/form|shr\w+)\/?$/.test(formUrl)) {
  const add = document.createElement('a');
  add.id = 'add';
  add.className = 'btn';
  add.href = formUrl;
  add.target = '_blank';
  add.rel = 'noopener noreferrer';
  add.textContent = '+ Add movie';
  localAdd.before(add);
  localAdd.classList.add('ghost');
  localAdd.textContent = 'Add to this browser only';
  message.textContent = 'Add movie opens Airtable in a new tab. Submissions appear in Airtable only.';
} else if (formUrl) {
  message.textContent = 'Invalid Airtable form link. You can still save movies in this browser.';
}
localAdd.onclick = () => {
  form.reset();
  if (active !== 'all') form.elements.kind.value = active;
  modal.showModal();
};
document.getElementById('cancel').onclick = () => modal.close();

function updateDownload() {
  DATA.sort((a, b) => Number(b.y) - Number(a.y));
  if (!additions.length) return;
  const header = 'Title,Year,Kind,Note,IMDb URL,Watched,Rating,Watched On,Rated By';
  function quote(value) {
    const safe = /^[=+@-]/.test(value) ? "'" + value : String(value);
    return '"' + safe.replaceAll('"', '""') + '"';
  }
  const lines = DATA.map(d => [d.t,d.y,d.k,d.n,d.u,'','','',''].map(quote).join(','));
  const csv = [header,...lines,''].join('\r\n');
  if (download.protocol === 'blob:') URL.revokeObjectURL(download.href);
  download.href = URL.createObjectURL(new Blob([csv], {type:'text/csv;charset=utf-8'}));
  download.download = 'holiday-romcom-watchlist.csv';
  download.textContent = '⬇ Download the CSV (' + DATA.length + ' movies)';
}
try {
  const saved = JSON.parse(localStorage.getItem(storageKey) || '[]');
  additions.push(...saved);
  DATA.unshift(...additions);
  updateDownload();
} catch {
  message.textContent = 'Could not load saved movies. Download your CSV before leaving.';
}
render();

form.onsubmit = event => {
  event.preventDefault();
  const fields = new FormData(form);
  const url = fields.get('url').match(/^https:\/\/(?:www\.)?imdb\.com\/title\/(tt\d+)/);
  const movie = {
    t: fields.get('title').trim(), y: fields.get('year'), k: fields.get('kind'),
    n: fields.get('note').trim(), u: url ? 'https://www.imdb.com/title/' + url[1] + '/' : ''
  };
  additions.unshift(movie);
  DATA.unshift(movie);
  try {
    localStorage.setItem(storageKey, JSON.stringify(additions));
    message.textContent = movie.t + ' saved in this browser and included in your CSV.';
  } catch {
    message.textContent = 'Browser storage unavailable. Download your CSV before leaving.';
  }
  modal.close();
  qEl.value = '';
  updateDownload();
  document.querySelector('[data-k="all"]').click();
};
