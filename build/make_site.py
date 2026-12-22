import csv, json, html

rows = list(csv.DictReader(open("holiday-romcom-watchlist.csv", newline="", encoding="utf-8")))
data = [{"t": r["Title"], "y": int(r["Year"]), "k": r["Kind"], "n": r["Note"], "u": r["IMDb URL"]} for r in rows]
kinds = ["Christmas", "Holiday", "New Year's", "Rom-com-adjacent"]
counts = {k: sum(1 for d in data if d["k"] == k) for k in kinds}

page = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Holiday Rom-Com Watchlist — 198 movies for family movie night</title>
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
td.y{white-space:nowrap;color:var(--muted);font-variant-numeric:tabular-nums}
td.t{font-weight:650}
td.n{color:var(--muted);min-width:280px}
a{color:var(--accent)}
.count{color:var(--muted);font-size:14px}
footer{margin-top:46px;padding-top:18px;border-top:1px solid var(--line);color:var(--muted);font-size:13.5px}
@media (max-width:620px){.cta{width:100%}.cta .btn{width:100%}}
</style>
</head>
<body>
<div class="wrap">
<header>
  <div>
    <div class="small" style="text-align:left;letter-spacing:.08em;text-transform:uppercase;font-weight:700;color:var(--accent)">Family movie night · Airtable-ready</div>
    <h1>Holiday Rom-Com Watchlist</h1>
    <p class="sub">__COUNT__ Christmas, holiday and New Year's romantic comedies — classics, modern theatre releases, streaming originals and TV movies — each with a one-line note and a direct IMDb link. Tracking columns are blank and ready for your family's Airtable base.</p>
  </div>
  <div class="cta">
    <a class="btn" href="holiday-romcom-watchlist.csv" download>⬇ Download the CSV (__COUNT__ movies)</a>
    <a class="btn ghost" href="AIRTABLE-SETUP-GUIDE.md">Read the setup guide (Markdown)</a>
    <div class="small">No Airtable account needed to download</div>
  </div>
</header>

<div class="stats">
  <div class="stat"><b>__COUNT__</b>movies</div>
  <div class="stat"><b>__CHRISTMAS__</b>Christmas</div>
  <div class="stat"><b>__HOLIDAY__</b>Holiday (incl. Hanukkah)</div>
  <div class="stat"><b>__NYE__</b>New Year's</div>
  <div class="stat"><b>__ADJ__</b>Rom-com-adjacent</div>
  <div class="stat"><b>1939–2023</b>release years</div>
</div>

<h2>1 · Import into Airtable (free plan, ~10 minutes)</h2>
<div class="grid2">
  <div class="card">
    <h3>Import &amp; fix the first column</h3>
    <ol>
      <li>Create a free Airtable account, then <b>Create base → Start from scratch</b>.</li>
      <li>Click <b>+ Add or import → CSV file</b>, upload <code>holiday-romcom-watchlist.csv</code>.</li>
      <li>Turn <b>Auto-select field types OFF</b>; keep <b>Use the first row as headers ON</b>; click <b>Import</b>.</li>
      <li>If an empty leftover first column appears: click the <code>Title</code> header → <b>Change primary field</b> → pick <code>Title</code>; then delete the old column (dropdown → <b>Delete field</b>). A primary field can't be deleted until you move it.</li>
    </ol>
  </div>
  <div class="card">
    <h3>Field types</h3>
    <ul>
      <li><code>Title</code> — single line text (primary)</li>
      <li><code>Year</code> — Number (integer)</li>
      <li><code>Kind</code> — Single select, colored options</li>
      <li><code>Note</code> — Long text</li>
      <li><code>IMDb URL</code> — URL</li>
      <li><code>Watched</code> — Checkbox (blank = unchecked)</li>
      <li><code>Rating</code> — Rating, <b>Maximum rating 5</b></li>
      <li><code>Watched On</code> — Date</li>
      <li><code>Rated By</code> — Single line text</li>
    </ul>
  </div>
  <div class="card">
    <h3>Views</h3>
    <ul>
      <li><b>To Watch</b> (grid): Filter → Where <code>Watched</code> is <b>unchecked</b>.</li>
      <li><b>Watched — Ranked</b> (grid): Filter → <code>Watched</code> is <b>checked</b>; Sort → <code>Rating</code> <b>9 → 1</b> (high to low). Ranking comes from this sort.</li>
      <li><b>Family Gallery</b> (gallery): card size <b>Large</b>; show <code>Rating</code>, <code>Kind</code>, <code>Year</code>, <code>Note</code> on the card.</li>
      <li>Optional <b>Browse by Kind</b>: group by <code>Kind</code>.</li>
    </ul>
  </div>
  <div class="card">
    <h3>Share with family</h3>
    <ul>
      <li><b>Simplest &amp; free:</b> open a view → <b>Share and sync → Create link to view</b>. Anyone with the link can view it in a browser with <b>no Airtable account</b>; it is read-only and updates live.</li>
      <li><b>To let family tick/rate:</b> invite them by email as <b>Editor</b>; they need an Airtable account. Free plan: up to <b>5 Creator/Editor collaborators</b> (including you, so about four family editors), 50 Commenters, unlimited read-only, 1,000 records/base.</li>
      <li><b>Free-plan caveat:</b> shared view links are "anyone with the link" — passwords/domain restrictions are paid features. Share only with family.</li>
      <li><b>Nice extra:</b> add a <code>Family Pick</code> checkbox (or <code>Suggested By</code>) column for input.</li>
    </ul>
  </div>
</div>
<p class="small" style="text-align:left;margin-top:12px">Full numbered steps, troubleshooting and verified-vs-not notes are in <a href="AIRTABLE-SETUP-GUIDE.md">AIRTABLE-SETUP-GUIDE.md</a>. Plan limits were checked against Airtable's Help Center in December 2026; I couldn't log into a live Airtable account to test the UI, so wording may shift slightly.</p>

<h2>2 · Browse the list</h2>
<div class="controls">
  <input id="q" type="search" placeholder="Search title, year, or note…" aria-label="Search movies">
  <button class="chip on" data-k="all">All</button>
  __FILTER_BUTTONS__
  <span class="count" id="count"></span>
</div>
<div class="tablewrap">
<table>
<thead><tr><th>Title</th><th>Year</th><th>Kind</th><th>Note</th><th>IMDb</th></tr></thead>
<tbody id="rows"></tbody>
</table>
</div>

<footer>
  <p><b>What the CSV contains:</b> <code>Title, Year, Kind, Note, IMDb URL, Watched, Rating, Watched On, Rated By</code>. The last four columns are intentionally empty — nothing is pre-watched or pre-rated.</p>
  <p><b>Verified:</b> every title, year and IMDb ID was matched against IMDb's public title dataset (title.basics.tsv.gz, snapshot 21 Dec 2026); all rows are feature films or TV movies, no IMDb ID repeats. <i>Remember the Night</i> is listed as 1940 (common release year; IMDb says 1939).</p>
  <p><b>Honest curation:</b> holiday comedies that lean light on romance are noted as such in their <code>Note</code> (e.g. <i>Christmas with the Kranks</i>, <i>Jingle All the Way</i>, <i>Last Holiday</i>); <i>Sleepless in Seattle</i> is the lone <code>Rom-com-adjacent</code> pick. Clearly non-holiday or non-romantic Christmas titles were left out.</p>
  <p>Static page — no tracking, no external requests. CSV and Markdown files sit beside this page.</p>
</footer>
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
  const out = DATA.filter(d => (active==='all'||d.k===active) && (!q || (d.t+' '+d.y+' '+d.n+' '+d.k).toLowerCase().includes(q)));
  rowsEl.innerHTML = out.map(d => `<tr><td class="t">${esc(d.t)}</td><td class="y">${d.y}</td><td><span class="tag ${cls[d.k]}">${esc(d.k)}</span></td><td class="n">${esc(d.n)}</td><td><a href="${d.u}" target="_blank" rel="noopener">IMDb ↗</a></td></tr>`).join('');
  countEl.textContent = out.length + ' of ' + DATA.length + ' movies';
}
qEl.addEventListener('input', render);
document.querySelectorAll('.chip[data-k]').forEach(b => b.addEventListener('click', () => {
  document.querySelectorAll('.chip[data-k]').forEach(x => x.classList.remove('on'));
  b.classList.add('on'); active = b.dataset.k; render();
}));
render();
</script>
</body>
</html>
'''

body = (page.replace("__COUNT__", str(len(data)))
            .replace("__CHRISTMAS__", str(counts["Christmas"]))
            .replace("__HOLIDAY__", str(counts["Holiday"]))
            .replace("__NYE__", str(counts["New Year's"]))
            .replace("__ADJ__", str(counts["Rom-com-adjacent"]))
            .replace("__FILTER_BUTTONS__", "\n  ".join(
                f'<button class="chip" data-k="{html.escape(k, quote=True)}">{html.escape(k)} ({counts[k]})</button>' for k in kinds))
            .replace("__DATA__", json.dumps(data, ensure_ascii=False, separators=(",", ":"))))
open("site/index.html", "w", encoding="utf-8").write(body)
print("wrote site/index.html", len(body), "bytes")
