const tabs = [...document.querySelectorAll('[role=tab]')];
let showWatched = false;
const panel = document.getElementById('list');
const moveStatus = document.getElementById('moveStatus');
function clearFilters() {
  active = 'all';
  qEl.value = '';
  document.querySelectorAll('.chip[data-k]').forEach(b => b.classList.toggle('on', b.dataset.k === active));
}
function selectTab(tab) {
  for (const item of tabs) {
    const selected = item === tab;
    item.setAttribute('aria-selected', selected);
    item.tabIndex = selected ? 0 : -1;
  }
  panel.hidden = tab.id === 'setupTab';
  document.getElementById('setup').hidden = !panel.hidden;
  if (!panel.hidden) {
    const nextWatched = tab.id === 'watchedTab';
    if (showWatched !== nextWatched) clearFilters();
    showWatched = nextWatched;
    document.getElementById('ratingHeading').hidden = !showWatched;
    panel.setAttribute('aria-labelledby', tab.id);
    moveStatus.textContent = '';
    document.getElementById('localAdd').closest('.controls').hidden = showWatched;
    document.getElementById('tracking').textContent = showWatched
      ? 'Highest ratings first. Uncheck Watched to return a movie to your Watchlist and keep its rating.'
      : 'Check Watched to move a movie to the Watched tab. Submit ratings from the Watched tab. Changes stay in this browser and export with your CSV.';
    for (const [name, sorted] of [['year', !showWatched], ['rating', showWatched]]) {
      const heading = document.getElementById(name + 'Heading');
      heading.textContent = (name === 'year' ? 'Year' : 'Rating') + (sorted ? ' ↓' : '');
      heading.setAttribute('aria-sort', sorted ? 'descending' : 'none');
    }
    render();
  }
  tab.focus();
}
tabs.forEach((tab, index) => {
  tab.onclick = () => selectTab(tab);
  tab.onkeydown = event => {
    const next = {Home:0, End:tabs.length-1, ArrowRight:(index+1)%tabs.length, ArrowLeft:(index+tabs.length-1)%tabs.length}[event.key];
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

const trackingKey = 'holidates.tracking.v1';
let tracking = new Map();
let visibleMovies = [];
for (const movie of DATA) movie.key = JSON.stringify([movie.t, movie.y]);
try {
  tracking = new Map(JSON.parse(localStorage.getItem(trackingKey) || '[]'));
} catch {
  message.textContent = 'Saved ratings could not be loaded. Export your changes before leaving.';
}

function trackingCells(movie) {
  const state = tracking.get(movie.key);
  const name = esc(movie.t + ' ' + movie.y);
  const checkbox = `<td class="watched"><label><input type="checkbox" aria-label="Watched ${name}" ${state?.watched ? 'checked' : ''}><span>Watched</span></label></td>`;
  if (!showWatched) return checkbox;
  const stars = [1,2,3,4,5].map(n => n <= state.rating ? '<span class="filled">★</span>' : '☆').join('');
  return checkbox + `<td class="rating"><div aria-hidden="true">${stars}</div>
    <button type="button" data-rate aria-label="${state.rating ? state.rating + ' out of 5. Edit rating for' : 'Rate'} ${name}">${state.rating ? 'Edit rating' : 'Rate movie'}</button></td>`;
}

function saveTracking(movie, state) {
  if (state.watched || state.rating) tracking.set(movie.key, state);
  else tracking.delete(movie.key);
  try {
    localStorage.setItem(trackingKey, JSON.stringify([...tracking]));
  } catch {
    message.textContent = 'Could not save in this browser. Download your CSV before leaving.';
  }
  updateDownload();
  render();
}

const ratingForm = document.getElementById('ratingForm');
const ratingDialog = ratingForm.closest('dialog');
let ratingMovie;
rowsEl.addEventListener('click', event => {
  const control = event.target.closest('input[type=checkbox],button[data-rate]');
  if (!control) return;
  const movie = visibleMovies[control.closest('tr').sectionRowIndex];
  const state = tracking.get(movie.key) || {};
  if (control.type === 'checkbox') {
    state.watched = control.checked;
    moveStatus.textContent = movie.t + ' moved to ' + (state.watched ? 'Watched' : 'Watchlist') + '.';
    saveTracking(movie, state);
  } else if (state.watched) {
    ratingMovie = movie;
    document.getElementById('ratingTitle').textContent = [movie.t, movie.y].filter(Boolean).join(' · ');
    ratingForm.elements.score.value = state.rating || '';
    ratingDialog.showModal();
  }
});

ratingForm.elements.dismiss.onclick = () => ratingDialog.close();
ratingForm.onsubmit = event => {
  event.preventDefault();
  const state = tracking.get(ratingMovie.key);
  ratingDialog.close();
  if (!state?.watched) return;
  state.rating = Number(ratingForm.elements.score.value);
  saveTracking(ratingMovie, state);
  moveStatus.textContent = ratingMovie.t + (state.rating ? ' rated ' + state.rating + ' out of 5.' : ' rating cleared.');
  const index = visibleMovies.indexOf(ratingMovie);
  rowsEl.rows[index]?.querySelector('[data-rate]')?.focus();
};

function refreshList() {
  DATA.sort((a, b) => Number(b.y) - Number(a.y));
  document.title = `Holiday Rom-Com Watchlist — ${DATA.length} movies for family movie night`;
  document.getElementById('movieTotal').textContent = DATA.length;
  const stats = document.querySelectorAll('.stat b');
  stats[0].textContent = DATA.length;
  kinds.forEach((kind, index) => {
    const count = DATA.filter(movie => movie.k === kind).length;
    stats[index + 1].textContent = count;
    document.querySelector(`[data-k="${kind}"]`).textContent = `${kind} (${count})`;
  });
  const years = DATA.map(movie => Number(movie.y)).filter(Boolean);
  stats[stats.length - 1].textContent = Math.min(...years) + '–' + Math.max(...years);
  updateDownload();
}

function updateDownload() {
  if (!additions.length && !tracking.size) {
    if (download.protocol === 'blob:') URL.revokeObjectURL(download.href);
    download.href = 'holiday-romcom-watchlist.csv';
    return;
  }
  const header = 'Title,Year,Kind,Note,IMDb URL,Watched,Rating,Watched On,Rated By';
  function quote(value) {
    const safe = /^[=+@-]/.test(value) ? "'" + value : String(value);
    return '"' + safe.replaceAll('"', '""') + '"';
  }
  const lines = DATA.map(d => {
    const state = tracking.get(d.key);
    return [d.t,d.y,d.k,d.n,d.u,state?.watched ? '1' : '',state?.watched && state.rating || '','',''].map(quote).join(',');
  });
  const csv = [header,...lines,''].join('\r\n');
  if (download.protocol === 'blob:') URL.revokeObjectURL(download.href);
  download.href = URL.createObjectURL(new Blob([csv], {type:'text/csv;charset=utf-8'}));
  download.download = 'holiday-romcom-watchlist.csv';
  download.textContent = '⬇ Download the CSV (' + DATA.length + ' movies)';
}
try {
  const saved = JSON.parse(localStorage.getItem(storageKey) || '[]');
  // New additions are prepended, so positions from the end stay stable.
  saved.forEach((movie, i) => { movie.key = 'local-' + (saved.length - i - 1); });
  additions.push(...saved);
  DATA.unshift(...additions);
  refreshList();
} catch {
  message.textContent = 'Could not load saved movies. Download your CSV before leaving.';
}
render();

form.onsubmit = event => {
  event.preventDefault();
  const fields = new FormData(form);
  const url = fields.get('url').match(/^https:\/\/(?:www\.)?imdb\.com\/title\/(tt\d+)/);
  const movie = {
    key: 'local-' + additions.length,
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
  refreshList();
  document.querySelector('[data-k="all"]').click();
};
