# Holidates

Find a holiday movie for family night. Browse 199 picks from 1939 to 2023, search by title or year, and filter by holiday. The Watchlist shows the newest releases first.

**Live watchlist** · <https://holiday-romcom-watchlist.hivecodes.app/>

**[Download the Airtable CSV](https://raw.githubusercontent.com/bizzybits/holidates/main/holiday-romcom-watchlist.csv)** · [Setup guide](AIRTABLE-SETUP-GUIDE.md) · [Movie sources and reuse](DATA.md)

## How to use Holidates

1. Open the [live watchlist](https://holiday-romcom-watchlist.hivecodes.app/). **Watched** opens first and shows the highest saved scores first. On a new browser it starts empty. Choose **Open Watchlist** to find your first movie.
2. In **Watchlist**, search by title, year, or a word from the notes. Use the holiday filters to narrow the list. If two movies share a title, check the year.
3. Select **Move to Watched** below a title. It moves to **Watched** immediately. To undo this, open **Watched** and select **Move to Watchlist**. Its saved score stays hidden until you mark it watched again.
4. To add a missing movie, select **+ Add movie** on **Watchlist**. If this opens Airtable, use **Add to this browser only** for a personal entry.
5. To back up your list, open **Airtable Setup** and choose **Download the CSV**. The file includes local additions and watched status. Only watched movies export scores. Download it before clearing browser data.

### Submitting a rating

If a form is configured, open **Watched** and select **Rate in Airtable**. Check the prefilled **Title** and **Year**, choose a score from 1 to 5, and submit. A restricted form may ask you to sign in.

**Where does my rating go?** The form creates a record in Airtable. The website keeps watched status and previously saved ratings in this browser. New Airtable ratings do not automatically appear on the site or in its CSV. Before submitting a second rating, check whether the base has an active automation to match submissions by title and year.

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
