import {createServer} from 'node:http';
import {readFile} from 'node:fs/promises';
import {pathToFileURL} from 'node:url';

const fields = ['Title', 'Year', 'Kind', 'Watched ✓', 'Rating ★', 'Matched movie ID'];

export async function readMovies({AIRTABLE_TOKEN, AIRTABLE_BASE, AIRTABLE_TABLE}, request = fetch) {
  if (!AIRTABLE_TOKEN || !/^app\w{14}$/.test(AIRTABLE_BASE) || !/^tbl\w{14}$/.test(AIRTABLE_TABLE)) {
    throw new Error('Missing Airtable configuration');
  }
  const url = new URL('https://api.airtable.com/v0/' + AIRTABLE_BASE + '/' + AIRTABLE_TABLE);
  for (const field of fields) url.searchParams.append('fields[]', field);
  const movies = new Map();
  const created = new Map();
  const signal = AbortSignal.timeout(12000);
  do {
    const response = await request(url.href, {
      headers:{Authorization:'Bearer ' + AIRTABLE_TOKEN}, signal, redirect:'error'
    });
    if (!response.ok) throw new Error('Airtable read failed');
    const {records, offset} = await response.json();
    for (const {fields: f, createdTime} of records) {
      const t = f.Title?.trim(), y = f.Year;
      if (!t || !Number.isInteger(y) || f['Matched movie ID']) continue;
      const key = JSON.stringify([t.toLowerCase().replace(/\s+/g, ' '), y]);
      // Do not expose an unprocessed duplicate while the automation runs.
      if (movies.has(key) && !(createdTime < created.get(key))) continue;
      created.set(key, createdTime);
      const watched = f['Watched ✓'] === true;
      const score = f['Rating ★'];
      const rating = watched && Number.isInteger(score) && score >= 1 && score <= 5 ? score : 0;
      movies.set(key, {t,y,k:f.Kind || '',watched,rating});
    }
    if (!offset) break;
    url.searchParams.set('offset', offset);
  } while (true);
  if (!movies.size) throw new Error('Empty Airtable response');
  return [...movies.values()];
}

const files = new Map(Object.entries({
  'index.html':'text/html', 'config.js':'text/javascript', 'lights.svg':'image/svg+xml',
  'winter.svg':'image/svg+xml', 'holiday-romcom-watchlist.csv':'text/csv',
  'AIRTABLE-SETUP-GUIDE.md':'text/markdown'
}));

export function app(load = () => readMovies(process.env)) {
  let pending, expires = 0;
  return createServer(async (req,res) => {
    res.setHeader('Cache-Control','no-store');
    if (req.method !== 'GET') return res.writeHead(405).end();
    const path = req.url.split('?')[0];
    if (path === '/api/movies') {
      // Share one paginated read across visitors and back off on failures.
      if (Date.now() >= expires) {
        expires = Date.now() + 60000;
        pending = load();
      }
      try {
        const body = JSON.stringify(await pending);
        res.writeHead(200, {'Content-Type':'application/json'}).end(body);
      } catch {
        res.writeHead(503).end();
      }
      return;
    }
    const file = path.slice(1) || 'index.html';
    if (!files.has(file)) return res.writeHead(404).end();
    try {
      const bytes = await readFile(new URL('./site/' + file, import.meta.url));
      res.writeHead(200, {'Content-Type':files.get(file) + '; charset=utf-8'}).end(bytes);
    } catch {
      res.writeHead(404).end();
    }
  });
}
if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  app().listen(Number(process.env.PORT || 8080), '0.0.0.0');
}
