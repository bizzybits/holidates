# holidates
holiday movies!

**Live watchlist** · <https://holiday-romcom-watchlist.hivecodes.app/>

Import the [198-movie CSV](holiday-romcom-watchlist.csv) using the [Airtable setup guide](AIRTABLE-SETUP-GUIDE.md).

Keep family ratings and viewing history in Airtable. The CSV is a blank template for tracking.

## Screenshots

![Desktop watchlist showing the holiday movie filters and newest releases](docs/screenshots/desktop.png)

| Mobile watchlist in dark mode | Airtable Setup on mobile |
| --- | --- |
| ![Mobile watchlist with search, category filters and movie count](docs/screenshots/mobile.png) | ![Airtable Setup tab with CSV download and field descriptions](docs/screenshots/setup.png) |

## Rebuild the site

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
