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
kinds = ["Christmas", "Holiday", "New Year's", "Rom-com-adjacent"]
counts = {k: sum(1 for d in data if d["k"] == k) for k in kinds}

# Search hints are derived from the notes. Additional facts are sourced in DATA.md.
themes = {
    "small town": r"small[- ]town", "second chance": r"exes|old flame|high school sweetheart|rekindle",
    "pretend relationship": r"fake|pretend", "Christmas magic": r"magic|time loop|time travel|enchanted",
    "family": r"siblings|parents|daughter|brother|sister", "winter": r"snow|skiing|blizzard",
    "wedding": r"wedding|bride|groom", "music": r"singer|musician|pop star|songwriter",
}
extras = {
    ("The Santa Clause", 1994): "Tim Allen, flying reindeer and a rooftop sleigh",
    ("The Santa Clause 2", 2002): "Tim Allen, Elizabeth Mitchell, North Pole, elves and a Christmas Eve marriage deadline",
}
catalog = []
for movie in data:
    tags = [name for name, pattern in themes.items() if re.search(pattern, movie["n"], re.I)]
    if extra := extras.get((movie["t"], movie["y"])):
        tags.append(extra)
    catalog.append({k: movie[k] for k in ("t", "y", "k", "n")} | {"tags": ", ".join(tags)})
Path("agent/catalog.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

page = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Holiday Rom-Com Watchlist — __COUNT__ movies</title>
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
__WINTER_CSS__
</style>
</head>
<body>
<div class="wrap">
<header>
  <div>
    <div class="eyebrow">❄ Elizabeth and Diego Present</div>
    <h1>Holiday Rom-Com Watchlist</h1>
    <p class="sub">We love watching holiday rom coms and want to share our list with you! Love you!</p>
  </div>
</header>

<div class="stats">
  <div class="stat"><b id="movieTotal">__COUNT__</b>movies</div>
  <div class="stat"><b>__CHRISTMAS__</b>Christmas</div>
  <div class="stat"><b>__HOLIDAY__</b>Holiday (incl. Hanukkah)</div>
  <div class="stat"><b>__NYE__</b>New Year's</div>
  <div class="stat"><b>__ADJ__</b>Rom-com-adjacent</div>
  <div class="stat"><b>__YEARS__</b>release years</div>
</div>

<div class="tabs" role="tablist" aria-label="Movie night">
  <button role="tab" id="watchedTab" aria-controls="list" aria-selected="false" tabindex="-1">Watched (<span id="watchedCount">0</span>)</button>
  <button role="tab" id="listTab" aria-controls="list" aria-selected="true">Watchlist</button>
  <button role="tab" id="setupTab" aria-controls="setup" aria-selected="false" tabindex="-1">Airtable Setup</button>
</div>
<section id="setup" role="tabpanel" aria-labelledby="setupTab" hidden tabindex="0">
  <div class="cta">
    <a class="btn" id="csv" href="holiday-romcom-watchlist.csv" download>⬇ Download the CSV (__COUNT__ movies)</a>
  </div>
  <p>The CSV includes the full list, watched status and ratings. You can add IMDb links, viewing dates and reviewer names to your copy.</p>
  <p><a href="AIRTABLE-SETUP-GUIDE.md" download>Download guide (Markdown)</a></p>
  __GUIDE__
</section>
<details id="ask" hidden>
  <summary><svg aria-hidden="true" width="16" height="16" viewBox="0 0 16 16" fill="currentColor"><path d="M6 2 Q7 8 12 9 Q7 10 6 16 Q5 10 0 9 Q5 8 6 2 M13 0 Q13 3 16 4 Q13 4 13 8 Q12 4 9 4 Q12 3 13 0"/></svg> Ask Holidates</summary>
  <form id="suggest">
    <label for="mood">What are you in the mood for tonight?</label>
    <div class="ideas">
      <button type="button">Surprise me</button><button type="button">Maximum Christmas</button>
      <button type="button">Make us laugh</button><button type="button">Something romantic</button>
      <button type="button">Based on our favorites</button><button type="button">Cozy small-town vibes</button>
    </div>
    <div class="controls">
      <input id="mood" required maxlength="400" placeholder="A Christmas movie with reindeer…">
      <button class="btn">Find a movie</button>
    </div>
    <small>Your request, movie details and family favorites go to OpenAI. Leave out personal information.</small>
  </form>
  <div id="suggestStatus" role="status"></div>
  <div id="picks"></div>
</details>
<section id="list" role="tabpanel" aria-labelledby="listTab">
<div class="controls">
  <span class="count" id="status" role="status"></span>
</div>
<div class="controls">
  <input id="q" type="search" placeholder="Search title, year, or note…" aria-label="Search movies">
  <button class="chip on" data-k="all">All</button>
  __FILTER_BUTTONS__
  <span class="count" id="count"></span>
</div>
<p class="count" id="tracking"></p>
<div id="empty" class="card" hidden>
  <p id="emptyText"></p>
  <button id="resetView" class="chip"></button>
</div>
<div class="tablewrap">
<table>
<thead><tr><th>Title</th><th id="yearHeading" aria-sort="descending">Year ↓</th><th id="ratingHeading" hidden>Rating</th><th>Kind</th><th>Note</th><th>IMDb</th></tr></thead>
<tbody id="rows">__STARTER_ROWS__</tbody>
</table>
</div>

<footer>
  <p>We’ve included a few holiday comedies that are light on romance. Look for them in the notes.</p>
  <p>Choose <b>Search ↗</b> to find a movie on IMDb by title.</p>
</footer>
</section>
</div>
<script>
const DATA = __DATA__;
const kinds = ["Christmas","Holiday","New Year's","Rom-com-adjacent"];
const cls = {"Christmas":"Christmas","Holiday":"Holiday","New Year's":"NewYears","Rom-com-adjacent":"Romcom"};
const rowsEl = document.getElementById('rows'), qEl = document.getElementById('q');
let active = 'all';
function esc(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
function render(){
  const q = qEl.value.trim().toLowerCase();
  const watchedCount = DATA.filter(d => tracking.get(d.key)?.watched).length;
  document.getElementById('watchedCount').textContent = watchedCount;
  const collection = DATA.filter(d => Boolean(tracking.get(d.key)?.watched) === showWatched);
  document.getElementById("count").textContent = collection.length + " total";
  const out = collection.filter(d => (active==='all'||d.k===active) && (!q || (d.t+' '+d.y+' '+d.n+' '+d.k).toLowerCase().includes(q)));
  if (showWatched) out.sort((a,b) => (tracking.get(b.key)?.rating || 0) - (tracking.get(a.key)?.rating || 0));
  rowsEl.innerHTML = out.map(d => `<tr><td class="t"><span>${esc(d.t)}</span></td><td class="y">${esc(d.y)}</td>${trackingCells(d)}<td class="category"><span class="tag ${cls[d.k] || ''}">${esc(d.k)}</span></td><td class="n">${esc(d.n)}</td><td>${movieLink(d)}</td></tr>`).join('');
  document.querySelector('.tablewrap').hidden = !out.length;
  document.getElementById('empty').hidden = Boolean(out.length);
  if (!out.length) {
    document.getElementById('emptyText').textContent = collection.length ? 'No movies match your filters.'
      : showWatched ? 'No watched movies yet.' : 'You’ve watched everything on your list.';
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
    f'<tr><td class="t">{html.escape(d["t"])}</td><td class="y">{d["y"]}</td>'
    f'<td class="category">{html.escape(d["k"])}</td>'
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
