const tabs = [...document.querySelectorAll('[role=tab]')];
let showWatched = false;
const panel = document.getElementById('list');
function clearFilters() {
  active = 'all';
  qEl.value = '';
  document.querySelectorAll('.chip[data-k]').forEach(b => b.classList.toggle('on', b.dataset.k === active));
}
function selectTab(tab, focus = true) {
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
    document.getElementById('tracking').textContent = showWatched ? 'Highest ratings first.' : '';
    for (const [name, sorted] of [['year', !showWatched], ['rating', showWatched]]) {
      const heading = document.getElementById(name + 'Heading');
      heading.textContent = (name === 'year' ? 'Year' : 'Rating') + (sorted ? ' ↓' : '');
      heading.setAttribute('aria-sort', sorted ? 'descending' : 'none');
    }
    render();
  }
  if (focus) tab.focus();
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

const message = document.getElementById('status');
const download = document.getElementById('csv');
function movieLink(movie) {
  const direct = /^https:\/\/(?:www\.)?imdb\.com\/title\/tt\d+\/?$/.test(movie.u);
  const href = direct ? movie.u : 'https://www.imdb.com/find/?q=' + encodeURIComponent(movie.t) + '&s=tt';
  return `<a href="${esc(href)}" target="_blank" rel="noopener noreferrer">${direct ? 'IMDb' : 'Search'} ↗</a>`;
}

const starter = DATA.slice();
const tracking = new Map();
function movieKey(movie) {
  return JSON.stringify([movie.t.trim().toLowerCase().replace(/\s+/g, ' '), Number(movie.y)]);
}

function trackingCells(movie) {
  const state = tracking.get(movie.key);
  if (!showWatched) return '';
  const stars = [1,2,3,4,5].map(n => n <= state.rating ? '<span class="filled">★</span>' : '☆').join('');
  const score = state.rating ? `<div role="img" aria-label="${state.rating} out of 5">${stars}</div>` : '';
  return `<td class="rating">${score || '—'}</td>`;
}

function refreshList() {
  DATA.sort((a, b) => Number(b.y) - Number(a.y));
  document.title = `Holiday Rom-Com Watchlist — ${DATA.length} movies`;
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
  const header = 'Title,Year,Kind,Note,IMDb URL,Watched,Rating,Watched On,Rated By';
  function quote(value) {
    const safe = /^\s*[=+@-]/.test(value) ? "'" + value : String(value);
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

// The form is the only write path. Match titles together with their release year.
function displayMovies(records) {
  const catalog = new Map(starter.map(movie => [movieKey(movie), movie]));
  tracking.clear();
  for (const record of records) {
    const key = movieKey(record);
    if (!catalog.has(key)) {
      catalog.set(key, {t:record.t, y:record.y, k:kinds.includes(record.k) ? record.k : '', n:'', u:''});
    }
    if (record.watched) tracking.set(key, {watched:true, rating:record.rating || 0});
  }
  DATA.length = 0;
  for (const [key, movie] of catalog) DATA.push({...movie, key});
  refreshList();
  render();
}

let snapshot = window.HOLIDATES_MOVIES || [];
displayMovies(snapshot);
selectTab(document.getElementById('watchedTab'), false);

let loading = false;
async function syncMovies() {
  if (loading || document.hidden) return;
  loading = true;
  try {
    const response = await fetch('/api/movies', {cache:'no-store'});
    if (!response.ok) throw new Error();
    const records = await response.json();
    if (!Array.isArray(records) || records.some(item => !item?.t || typeof item.t !== 'string' || !Number.isInteger(item.y))) throw new Error();
    if (JSON.stringify(records) !== JSON.stringify(snapshot)) {
      displayMovies(records);
      snapshot = records;
    }
    message.textContent = '';
  } catch {
    message.textContent = 'Airtable refresh unavailable. Showing the last loaded list.';
  } finally {
    loading = false;
  }
}
if (window.HOLIDATES_LIVE) {
  syncMovies();
  window.addEventListener('focus', syncMovies);
  document.addEventListener('visibilitychange', syncMovies);
  setInterval(syncMovies, 60000);
}

if (window.HOLIDATES_AGENT && location.protocol.startsWith('http')) {
  const form = document.getElementById('suggest');
  const mood = document.getElementById('mood');
  const status = document.getElementById('suggestStatus');
  const cards = document.getElementById('picks');
  document.getElementById('ask').hidden = false;
  for (const idea of form.querySelectorAll('.ideas button')) {
    idea.onclick = () => {
      mood.value = idea.textContent;
      mood.focus();
    };
  }
  form.onsubmit = async event => {
    event.preventDefault();
    if (!mood.value.trim() || form.getAttribute('aria-busy') === 'true') return;
    form.setAttribute('aria-busy','true');
    for (const field of form.elements) field.disabled = true;
    cards.replaceChildren();
    status.textContent = 'Checking the watchlist…';
    try {
      const response = await fetch('/api/recommendations',{
        method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({query:mood.value.trim()}),signal:AbortSignal.timeout(35000)
      });
      if (response.status === 429) {
        status.textContent = 'Hourly suggestion limit reached. Try again next hour.';
        return;
      }
      if (!response.ok) throw new Error();
      const picks = await response.json();
      for (const pick of picks) {
        const card = document.createElement('article');
        const heading = document.createElement('strong');
        heading.textContent = pick.title + ' (' + pick.year + ')' + (pick.watched ? ' · Watched' : '');
        card.append(heading,pick.reason);
        cards.append(card);
      }
      status.textContent = picks.length ? 'Tonight’s picks' : 'No confirmed matches. Try a different theme or year.';
    } catch {
      status.textContent = 'Suggestions are unavailable right now. You can still browse the watchlist.';
    } finally {
      form.removeAttribute('aria-busy');
      for (const field of form.elements) field.disabled = false;
    }
  };
}
