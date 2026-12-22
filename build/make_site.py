import csv, json, html, re
from pathlib import Path
from markdown_it import MarkdownIt

guide = MarkdownIt("commonmark", {"html": False}).enable("table").render(
    Path("AIRTABLE-SETUP-GUIDE.md").read_text(encoding="utf-8")
)

with open("holiday-romcom-watchlist.csv", newline="", encoding="utf-8") as source:
    rows = list(csv.DictReader(source))
if any(r[field] for r in rows for field in ("IMDb URL", "Watched", "Rating", "Watched On", "Rated By")):
    raise ValueError("Keep links and family tracking data out of the public starter CSV.")
data = [{"t": r["Title"], "y": int(r["Year"]), "k": r["Kind"], "n": r["Note"], "u": r["IMDb URL"]} for r in rows]
posters = json.loads(Path("build/posters.json").read_text(encoding="utf-8"))
for movie in data:
    key = f'{movie["t"]} ({movie["y"]})'
    poster = posters.get(key, "")
    if poster and not re.fullmatch(r"tt[0-9]+", poster):
        raise ValueError(f"Invalid poster reference for {key}")
    movie["poster"] = poster

def title_cell(movie):
    image = ""
    if movie["poster"]:
        image = (f'<img src="https://images.metahub.space/poster/small/{movie["poster"]}/img" '
                 'alt="" width="48" height="72" loading="lazy" decoding="async" referrerpolicy="no-referrer">')
    return (f'<div class="movieTitle"><span class="poster" aria-hidden="true">{image}</span>'
            f'<span>{html.escape(movie["t"])}</span></div>')

kinds = ["Christmas", "Holiday", "New Year's", "Rom-com-adjacent"]
counts = {k: sum(1 for d in data if d["k"] == k) for k in kinds}

page = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Holiday Rom-Com Watchlist — __COUNT__ movies for family movie night</title>
<style>
:root{--bg:#fffaf4;--card:#fff;--ink:#2b2119;--muted:#7a6a5c;--line:#eadfd2;--accent:#b23a2e;--accent2:#1f6b5c;--chip:#f6e9dc}
@media (prefers-color-scheme:dark){:root{--bg:#1b1613;--card:#241e1a;--ink:#f3ece4;--muted:#b9a999;--line:#3a302a;--accent:#ff8a7a;--accent2:#6fd0bd;--chip:#332a24}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.wrap{max-width:1060px;margin:0 auto;padding:28px 20px 70px}
header{display:flex;flex-wrap:wrap;gap:22px;align-items:flex-end;justify-content:space-between;border-bottom:2px solid var(--line);padding-bottom:20px}
h1{font-family:Georgia,"Times New Roman",serif;font-size:clamp(30px,4.6vw,46px);line-height:1.05;margin:0 0 8px;letter-spacing:-.5px}
.sub{color:var(--muted);margin:0;max-width:62ch}
.cta{display:flex;flex-direction:column;gap:8px;min-width:250px}
.btn{display:inline-block;background:var(--accent);color:#fff;text-decoration:none;font-weight:700;padding:13px 20px;border-radius:10px;text-align:center;border:2px solid var(--accent)}
.btn:hover{filter:brightness(1.08)}
.btn.ghost{background:transparent;color:var(--ink);border-color:var(--line);font-weight:600}
.small{font-size:13px;color:var(--muted);text-align:center}
.stats{display:flex;flex-wrap:wrap;gap:10px;margin:22px 0 6px}
.stat{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px 14px;font-size:14px}
.stat b{font-size:20px;margin-right:4px}
h2{font-family:Georgia,"Times New Roman",serif;font-size:26px;margin:42px 0 10px}
h3{font-size:17px;margin:22px 0 6px}
p{margin:8px 0}
ol,ul{margin:8px 0 8px 20px;padding:0}
li{margin:5px 0}
code{background:var(--chip);padding:1px 6px;border-radius:5px;font-size:14px}
.grid2{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:18px;margin-top:14px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px 20px}
.card h3{margin-top:0}
.tag{display:inline-block;font-size:12px;font-weight:700;padding:2px 9px;border-radius:999px;background:var(--chip);margin-right:4px}
.tag.Christmas{background:#fbe0dc;color:#8f271d}
.tag.Holiday{background:#dff1ec;color:#175a4d}
.tag.NewYears{background:#e1e8fb;color:#27448f}
.tag.Romcom{background:#f3e3f6;color:#6b2b7a}
@media (prefers-color-scheme:dark){
 .tag.Christmas{background:#4a2420;color:#ffb3a8}
 .tag.Holiday{background:#1e3d36;color:#9be5d5}
 .tag.NewYears{background:#26325a;color:#b9c8ff}
 .tag.Romcom{background:#3e2744;color:#e6b5f0}
}
.controls{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:14px 0 10px}
input[type=search]{flex:1;min-width:200px;padding:10px 12px;border:1px solid var(--line);border-radius:10px;background:var(--card);color:var(--ink);font:inherit}
.chip{border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:999px;padding:6px 13px;cursor:pointer;font:inherit;font-size:14px}
.chip.on{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.tablewrap{overflow-x:auto;border:1px solid var(--line);border-radius:12px;background:var(--card)}
table{border-collapse:collapse;width:100%;font-size:14.5px}
th,td{text-align:left;padding:9px 12px;border-bottom:1px solid var(--line);vertical-align:top}
th{position:sticky;top:0;background:var(--card);font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}
tr:last-child td{border-bottom:none}
td:last-child a,th[aria-sort]{white-space:nowrap}
td.y{white-space:nowrap;color:var(--muted);font-variant-numeric:tabular-nums}
td.t{font-weight:650}
td.n{color:var(--muted);min-width:280px}
a{color:var(--accent)}
.count{color:var(--muted);font-size:14px}
footer{margin-top:46px;padding-top:18px;border-top:1px solid var(--line);color:var(--muted);font-size:13.5px}
@media (max-width:620px){.cta{width:100%}.cta .btn{width:100%}}
.tabs{display:flex;gap:18px;border-bottom:1px solid var(--line);margin:20px 0}
button{cursor:pointer;font:inherit}
.tabs button{background:none;color:var(--muted);border:0;border-bottom:3px solid transparent;padding:10px 4px;font-weight:700}
.tabs [aria-selected=true]{color:var(--accent);border-color:currentColor}
#setup{max-width:820px;overflow-wrap:anywhere}
#setup h1{font-size:28px}
#setup table{display:block;overflow:auto;background:var(--card)}
dialog{width:min(420px,94vw);color:var(--ink)}
dialog::backdrop{background:#0007}
dialog h2{margin:0}
dialog label{display:block;margin:12px 0;font-weight:600}
dialog input,dialog select{display:block;width:100%;font:inherit;font-weight:400;padding:8px;border:1px solid var(--line);border-radius:7px;color:inherit;background:var(--bg)}
__WINTER_CSS__
</style>
</head>
<body>
<div class="wrap">
<header>
  <div>
    <div class="eyebrow">❄ Family movie night</div>
    <h1>Holiday Rom-Com Watchlist</h1>
    <p class="sub">Pick from <span id="movieTotal">__COUNT__</span> holiday favorites, from classic romances to New Year’s comedies. Find the CSV and import instructions in the Airtable Setup tab.</p>
  </div>
</header>

<div class="stats">
  <div class="stat"><b>__COUNT__</b>movies</div>
  <div class="stat"><b>__CHRISTMAS__</b>Christmas</div>
  <div class="stat"><b>__HOLIDAY__</b>Holiday (incl. Hanukkah)</div>
  <div class="stat"><b>__NYE__</b>New Year's</div>
  <div class="stat"><b>__ADJ__</b>Rom-com-adjacent</div>
  <div class="stat"><b>__YEARS__</b>release years</div>
</div>

<div class="tabs" role="tablist" aria-label="Movie night">
  <button role="tab" id="listTab" aria-controls="list" aria-selected="true">Watchlist</button>
  <button role="tab" id="watchedTab" aria-controls="list" aria-selected="false" tabindex="-1">Watched (<span id="watchedCount">0</span>)</button>
  <button role="tab" id="setupTab" aria-controls="setup" aria-selected="false" tabindex="-1">Airtable Setup</button>
</div>
<section id="setup" role="tabpanel" aria-labelledby="setupTab" hidden tabindex="0">
  <div class="cta">
    <a class="btn" id="csv" href="holiday-romcom-watchlist.csv" download>⬇ Download the CSV (__COUNT__ movies)</a>
  </div>
  <p><a href="AIRTABLE-SETUP-GUIDE.md" download>Download guide (Markdown)</a></p>
  __GUIDE__
</section>
<section id="list" role="tabpanel" aria-labelledby="listTab">
<div class="controls">
  <button class="btn" id="localAdd">+ Add movie</button>
  <span class="count" id="status" role="status">Movies you add stay in this browser and appear in your CSV download.</span>
</div>
<dialog class="card" aria-labelledby="newTitle">
  <form id="movie">
    <h2 id="newTitle">Add to this browser only</h2>
    <p>Only the title is required. This saves to your browser and doesn’t sync to Airtable.</p>
    <label>Title<input name="title" required pattern=".*\S.*" autofocus maxlength="250"></label>
    <label>Year<input type="number" name="year" min="1888" max="9999"></label>
    <label>Kind<select name="kind"></select></label>
    <label>Note<input name="note" maxlength="500"></label>
    <label>IMDb URL<input type="url" name="url" placeholder="https://www.imdb.com/title/tt…" pattern="https://(www\.)?imdb\.com/title/tt[0-9]+.*" title="Use an HTTPS IMDb title link"></label>
    <div class="controls"><button class="btn">Save movie</button>
    <button type="button" class="btn ghost" id="cancel">Cancel</button></div>
  </form>
</dialog>
<div class="controls">
  <input id="q" type="search" placeholder="Search title, year, or note…" aria-label="Search movies">
  <button class="chip on" data-k="all">All</button>
  __FILTER_BUTTONS__
  <span class="count" id="count"></span>
</div>
<p class="count" id="tracking">Check Watched to move a movie to the Watched tab. Select a star to rate it, or select the same star to clear it. Changes stay in this browser and export with your CSV.</p>
<p id="moveStatus" role="status"></p>
<div id="empty" class="card" hidden>
  <p id="emptyText"></p>
  <button id="resetView" class="chip"></button>
</div>
<div class="tablewrap">
<table>
<thead><tr><th>Title</th><th id="yearHeading" aria-sort="descending">Year ↓</th><th>Watched</th><th id="ratingHeading">Rating</th><th>Kind</th><th>Note</th><th>IMDb</th></tr></thead>
<tbody id="rows">__STARTER_ROWS__</tbody>
</table>
</div>

<footer>
  <p><b>What the CSV contains:</b> <code>Title, Year, Kind, Note, IMDb URL, Watched, Rating, Watched On, Rated By</code>. Watched and Rating reflect your selections. Watched On and Rated By are blank for you to fill in.</p>
  <p>Poster artwork via MetaHub. Artwork belongs to its respective rights holders.</p>
  <p>IMDb search links use the movie title. The starter CSV leaves IMDb URLs blank so you can add your own links.</p>
  <p><b>Honest curation:</b> holiday comedies that lean light on romance are noted as such in their <code>Note</code> (e.g. <i>Christmas with the Kranks</i>, <i>Jingle All the Way</i>, <i>Last Holiday</i>); <i>Sleepless in Seattle</i> is the lone <code>Rom-com-adjacent</code> pick. Clearly non-holiday or non-romantic Christmas titles were left out.</p>
  <p>The CSV includes the starter list and movies added to this browser. It does not pull records from Airtable.</p>
</footer>
</section>
</div>
<script>
const DATA = __DATA__;
const kinds = ["Christmas","Holiday","New Year's","Rom-com-adjacent"];
const cls = {"Christmas":"Christmas","Holiday":"Holiday","New Year's":"NewYears","Rom-com-adjacent":"Romcom"};
const rowsEl = document.getElementById('rows'), qEl = document.getElementById('q'), countEl = document.getElementById('count');
let active = 'all';
function esc(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
function render(){
  const q = qEl.value.trim().toLowerCase();
  const watchedCount = DATA.filter(d => tracking.get(d.key)?.watched).length;
  document.getElementById('watchedCount').textContent = watchedCount;
  const collection = DATA.filter(d => Boolean(tracking.get(d.key)?.watched) === showWatched);
  const out = collection.filter(d => (active==='all'||d.k===active) && (!q || (d.t+' '+d.y+' '+d.n+' '+d.k).toLowerCase().includes(q)));
  if (showWatched) out.sort((a,b) => (tracking.get(b.key)?.rating || 0) - (tracking.get(a.key)?.rating || 0));
  visibleMovies = out;
  rowsEl.innerHTML = out.map((d, index) => `<tr><td class="t">${movieTitle(d, index)}</td><td class="y">${esc(d.y)}</td>${trackingCells(d)}<td class="category"><span class="tag ${cls[d.k]}">${esc(d.k)}</span></td><td class="n">${esc(d.n)}</td><td>${movieLink(d)}</td></tr>`).join('');
  countEl.textContent = out.length + ' of ' + collection.length + (showWatched ? ' watched' : ' to watch');
  document.querySelector('.tablewrap').hidden = !out.length;
  document.getElementById('empty').hidden = Boolean(out.length);
  if (!out.length) {
    document.getElementById('emptyText').textContent = collection.length ? 'No movies match your filters.'
      : showWatched ? 'No watched movies yet. Check Watched on a movie to see it here.' : 'You’ve watched everything on your list.';
    const reset = document.getElementById('resetView');
    reset.textContent = collection.length ? 'Clear filters' : showWatched ? 'Open Watchlist' : 'See watched movies';
    reset.onclick = () => {
      if (collection.length) {
        clearFilters();
        render();
        qEl.focus();
      } else selectTab(document.getElementById(showWatched ? 'listTab' : 'watchedTab'));
    };
  }
}
qEl.addEventListener('input', render);
document.querySelectorAll('.chip[data-k]').forEach(b => b.addEventListener('click', () => {
  document.querySelectorAll('.chip[data-k]').forEach(x => x.classList.remove('on'));
  b.classList.add('on'); active = b.dataset.k; render();
}));
</script>
<script src="config.js"></script>
<script>__WATCHLIST_JS__</script>
</body>
</html>
'''

# Include readable starter rows even when scripts are blocked or unavailable.
starter_rows = "".join(
    f'<tr><td class="t">{title_cell(d)}</td><td class="y">{d["y"]}</td>'
    f'<td></td><td></td><td class="category">{html.escape(d["k"])}</td>'
    f'<td class="n">{html.escape(d["n"])}</td><td></td></tr>'
    for d in data
)
body = (page.replace("__STARTER_ROWS__", starter_rows)
            .replace("__WINTER_CSS__", Path("site/winter.css").read_text(encoding="utf-8"))
            .replace("__WATCHLIST_JS__", Path("site/watchlist.js").read_text(encoding="utf-8"))
            .replace("__GUIDE__", guide).replace("__COUNT__", str(len(data)))
            .replace("__YEARS__", f"{min(d['y'] for d in data)}–{max(d['y'] for d in data)}")
            .replace("__CHRISTMAS__", str(counts["Christmas"]))
            .replace("__HOLIDAY__", str(counts["Holiday"]))
            .replace("__NYE__", str(counts["New Year's"]))
            .replace("__ADJ__", str(counts["Rom-com-adjacent"]))
            .replace("__FILTER_BUTTONS__", "\n  ".join(
                f'<button class="chip" data-k="{html.escape(k, quote=True)}">{html.escape(k)} ({counts[k]})</button>' for k in kinds))
            .replace("__DATA__", json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")))
for filename in ("holiday-romcom-watchlist.csv", "AIRTABLE-SETUP-GUIDE.md"):
    Path("site", filename).write_bytes(Path(filename).read_bytes())
open("site/index.html", "w", encoding="utf-8").write(body)
print("wrote site/index.html", len(body), "bytes")
