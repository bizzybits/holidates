# Holidates

Find a holiday movie for family night. Browse the live watchlist, search by title or year, and filter by holiday. The Watchlist shows the newest releases first.

**Live watchlist** · <https://holidates.onrender.com/>

[Architecture, design decisions and security review](docs/architecture.md)

**[Download the Airtable CSV](https://raw.githubusercontent.com/bizzybits/holidates/main/holiday-romcom-watchlist.csv)** · [Setup guide](AIRTABLE-SETUP-GUIDE.md) · [Movie sources and reuse](DATA.md)

## How to use Holidates

1. Open [Holidates](https://holidates.onrender.com/). **Watched** lists the highest ratings first. A dash means the movie has no score.
2. Choose **Watchlist** to browse the remaining movies. Search by title, year, or a word in the notes. Use the holiday filters to narrow the list. The total beside the filters counts every movie in the current tab, even while you search or filter.
3. Choose **Airtable Setup → Download the CSV** to save the full list. Only watched movies export scores. The note beside the download explains which details you can add to your copy.

### Ask Holidates

On the live site, open **✨ Ask Holidates**, type a request or select a prompt, then choose **Find a movie**.
Expect up to three suggestions, usually unwatched. Try “A Christmas movie with reindeer”
or “Based on our favorites”. Results depend on the available plot notes and can be wrong.

![Example suggestion with simulated model output](docs/screenshots/ask.png)

### Updating the list

Keep the Airtable form private and open it from your own bookmark. Restrict access in Airtable if the link was previously public. Enter the title and release year exactly as listed. For a new movie, leave **Watched** unchecked to add it to the watchlist. To mark a film watched, check **Watched** and optionally choose a rating. Submit the form to save. Opening it or closing it without submitting leaves the list unchanged.

The website has no local editing controls. The live feed reads the shared Airtable table, so changes made directly by base editors also appear. Previously saved browser history remains in browser storage and is not uploaded or used to override the shared list.

## Start a family watchlist

1. Save [holiday-romcom-watchlist.csv](holiday-romcom-watchlist.csv) using GitHub’s **Download raw file** button if the direct link opens as text.
2. Import the CSV into a new Airtable table using the first row as headers. If you already track movies, compare the new table with your existing one before combining them. Match on both title and year because some films share a title.
3. Follow the [setup guide](AIRTABLE-SETUP-GUIDE.md) to create **To Watch** and **Watched — Ranked** views.

Each row includes the title, year, category and a short note. The IMDb URL and four tracking fields start blank. The website offers IMDb searches and exports the displayed catalog. The starter file does not include changes made in Airtable.

## Screenshots

![Desktop watchlist showing the holiday movie filters and newest releases](docs/screenshots/desktop.png)

| Mobile watchlist in dark mode | Airtable Setup on mobile |
| --- | --- |
| ![Mobile watchlist with search, category filters and tab total](docs/screenshots/mobile.png) | ![Airtable Setup tab with CSV download and field descriptions](docs/screenshots/setup.png) |

## Run locally

Open `site/index.html` in a browser to try the watchlist without installing anything.

### Rebuild the site

From the repository root, run these commands with Python 3. Install the Markdown renderer as shown below.

```sh
python3 -m pip install markdown-it-py
python3 build/make_site.py
```

Open `site/index.html` to preview the watchlist.

## Deploy on Render

The live app runs as a Node.js web service. The starter CSV contains 199 movies from 1939 to 2023. The live list changes as you update Airtable.

1. Connect the GitHub repository to a Render **Web Service**. Select `main`, choose Node, and leave the root directory blank.
2. Use the following build command to enable the live feed and recommendations in the deployed copy of `site/config.js`.

   ```sh
   echo 'window.HOLIDATES_LIVE = true; window.HOLIDATES_AGENT = true;' > site/config.js
   ```

3. Set the start command to `node server.mjs`.
4. In Render’s **Environment** settings, add `AIRTABLE_BASE` (base ID), `AIRTABLE_TABLE` (table ID), `AIRTABLE_TOKEN` (read-only token for that base), and `OPENAI_API_KEY`. Keep credentials out of Git and browser files.
5. Deploy, check that `/api/movies` returns the watchlist, then try **Ask Holidates**. Recommendations use the paid OpenAI API even on Render’s free plan.

## Airtable setup for the website

Keep deployment configuration outside Git. For a static preview, the repository includes only the starter catalog. For a server deployment with Node.js 22, prepare a clean directory.

```sh
mkdir -p deploy/app
cp -R site agent deploy/app/
cp server.mjs deploy/app/
```

In the deployment copy of `site/config.js`, enable the same-origin feed.

```js
window.HOLIDATES_LIVE = true;
```

Set `AIRTABLE_BASE` and `AIRTABLE_TABLE` to the corresponding IDs and supply `AIRTABLE_TOKEN` through the server's secret store. Use a personal access token with only `data.records:read` for this base. Never put it in a browser file. Run `node server.mjs` inside the deployment directory. The server listens on `PORT` (default 8080).

The feed reads **Title**, **Year**, **Kind**, **Watched ✓** (checkbox), **Rating ★** (five stars) and **Matched movie ID**. Keep the form automation enabled to apply submissions to the unique original movie by title and year. The feed skips submissions marked with a matched ID. Only title, year, kind, watched status and watched scores are public. Restrict the form audience in Airtable before sharing the site.

The page checks for updates on load, when you return to the tab, and every minute while visible. The server caches reads for one minute. Airtable automation delays and API limits can affect refresh time. For a fallback, set `window.HOLIDATES_MOVIES` in the deployment config to a public array of objects with `t` (title), `y` (year), `k` (kind), `watched` and `rating`. A failed refresh retains the last loaded list.

### Enable recommendations on Node.js

Set `OPENAI_API_KEY` in the server secret store and add `window.HOLIDATES_AGENT = true;`
to the deployment copy of `site/config.js`. Keep the Airtable feed enabled. Remove any
legacy form URL from both the deployed configuration and embedded snapshots before publication.
Static hosting alone cannot serve recommendations.

`POST /api/recommendations` accepts JSON with a `query` of up to 400 characters.
The server shares the one-minute feed cache and joins it to `agent/catalog.json` by
normalized title and year. Rebuild after CSV edits. GPT-4.1 mini selects search filters
and ranks matches using structured output. OpenAI receives the request, candidate movie
details and up to eight favorites rated four or five stars. No Airtable write access is used.
The server validates IDs and renders explanations as plain text.

Each request uses at most two model calls. The public route allows 20 requests per UTC hour
per process, resetting on restart. This is a shared limit, not a billing cap. Configure
provider spending alerts and restrict access at the host if needed.

### Publishing a static snapshot

For static hosting, copy `site/` into a clean deployment directory such as `deploy/app/site/`. Set `window.HOLIDATES_MOVIES` in that copy of `config.js`, leaving live polling off. Use only trusted public configuration. Escape `<` in JSON strings as `\u003c`.

```sh
python3 build/embed_config.py deploy/app/site
```

Run this after every build or snapshot update, then publish just the staged site directory. The generated page includes its own copy of the scores so an unavailable or stale config file cannot hide them. Keep the deployment copy out of Git.

## License and data

The Holidates software is available under the [MIT License](LICENSE). The movie collection, notes and embedded watchlist data are excluded. See [watchlist sources and reuse](DATA.md) before redistributing the content.

## Check the build

After rebuilding, run the browser checks from the repository root.

```sh
python3 -m pip install playwright
python3 -m playwright install chromium
python3 tests/check_site.py
node --test tests/*.test.mjs
```

These checks simulate OpenAI and Airtable. They verify legacy settings cannot restore the form button.

For an optional **paid** evaluation, run `node tests/evaluate.mjs` with the server key
in the environment. The six baseline prompts in `tests/evals.json` and seven additional
cases in `tests/evaluate.mjs` use the public catalog and synthetic records only.
The paired personalization cases swap five-star and one-star ratings across two series.
Two plot queries check every result against a known title. Three injection cases check
user and catalog instructions, including a request with no movie intent.
Each case makes one or two OpenAI calls. Run a subset with, for example,
`node --test --test-name-pattern=personalization tests/evaluate.mjs`.
Review the printed reasons for accuracy. Passing these examples does not guarantee
consistent results across runs or protection against every injection.
