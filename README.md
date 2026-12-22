# Holidates

Find a holiday movie for family night. Browse 199 picks from 1939 to 2023, search by title or year, and filter by holiday. The newest releases appear first.

**Live watchlist** · <https://holiday-romcom-watchlist.hivecodes.app/>

**[Download the Airtable CSV](https://raw.githubusercontent.com/bizzybits/holidates/main/holiday-romcom-watchlist.csv)** · [Setup guide](AIRTABLE-SETUP-GUIDE.md) · [Movie sources and reuse](DATA.md)

Both lists show small poster thumbnails. For a movie you add locally, include its IMDb title URL to request a poster. A snowflake appears when artwork is unavailable. See [poster sources and privacy](DATA.md#poster-thumbnails).

## Track movie nights

Check **Watched** to move a movie from **Watchlist** to **Watched**, where the highest ratings appear first. Uncheck it to move it back without losing its rating. Select one to five stars on any movie. Select the same star again to clear the rating. Each browser keeps its own ratings and checkmarks. Download the CSV in **Airtable Setup** to back them up before clearing site data. Changes do not sync to Airtable automatically.

## Start a family watchlist

1. Save [holiday-romcom-watchlist.csv](holiday-romcom-watchlist.csv) using GitHub’s **Download raw file** button if the direct link opens as text.
2. Import the CSV into a new Airtable table using the first row as headers. If you already track movies, compare the new table with your existing one before combining them. Match on both title and year because some films share a title.
3. Follow the [setup guide](AIRTABLE-SETUP-GUIDE.md) to create **To Watch** and **Watched — Ranked** views.

Each row includes the title, year, category and a short note. The IMDb URL and four tracking fields start blank. The website offers IMDb searches and lets you export movies added in your browser. The starter file does not include changes made in Airtable.

## Screenshots

![Desktop watchlist showing the holiday movie filters and newest releases](docs/screenshots/desktop.png)

| Mobile watchlist in dark mode | Airtable Setup on mobile |
| --- | --- |
| ![Mobile watchlist with search, category filters and movie count](docs/screenshots/mobile.png) | ![Airtable Setup tab with CSV download and field descriptions](docs/screenshots/setup.png) |

## Run locally

Open `site/index.html` in a browser to try the watchlist without installing anything.

### Rebuild the site

From the repository root, run these commands with Python 3. Install the Markdown renderer as shown below.

```sh
python3 -m pip install markdown-it-py
python3 build/make_site.py
```

Open `site/index.html` to preview the watchlist.

### Serve poster thumbnails from your own site

The regular build loads poster images from MetaHub. For a deployment with local copies, confirm you have permission to host the artwork and run `python3 build/prepare_posters.py` after rebuilding. Publish only `deploy/with-posters/`. The thumbnail files stay out of Git. The optional form configuration for that build belongs in `deploy/with-posters/config.js`.

## Optional Airtable form

By default, **+ Add movie** saves to the current browser. Use **Airtable Setup** to export the CSV before clearing site data.

To accept submissions in your own base, publish an Airtable form for your watchlist table. Choose who may submit in Airtable. Copy the site into a fresh deployment directory after building.

```sh
mkdir -p deploy
cp -R site/. deploy/
```

Edit `deploy/config.js` and replace the empty string with the form’s share link, for example

```js
window.HOLIDATES_FORM_URL = "https://airtable.com/appEXAMPLE/pagEXAMPLE/form";
```

Publish the contents of `deploy/`. Reapply your configuration after copying a new build. The deployment directory is ignored by Git, but every visitor can see the deployed form URL. Keep API tokens out of this file. Use a direct Airtable form link without query parameters.

With a valid URL, **+ Add movie** opens the form and **Add to this browser only** keeps the local option. Airtable submissions do not sync back to this static site or its CSV.

## License and data

The Holidates software is available under the [MIT License](LICENSE). The movie collection, notes and embedded watchlist data are excluded. See [watchlist sources and reuse](DATA.md) before redistributing the content.

## Check the build

After rebuilding, run the browser checks from the repository root.

```sh
python3 -m pip install playwright
python3 -m playwright install chromium
python3 tests/check_site.py
```

These checks use a sample form URL and do not submit any records.
