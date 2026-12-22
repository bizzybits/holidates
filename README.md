# holidates
holiday movies!

[Browse the watchlist](https://holiday-romcom-watchlist.hivecodes.app/) or import the [198-movie CSV](holiday-romcom-watchlist.csv) using the [Airtable setup guide](AIRTABLE-SETUP-GUIDE.md).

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
cp holiday-romcom-watchlist.csv AIRTABLE-SETUP-GUIDE.md site/
```

Open `site/index.html` to preview the watchlist.

The Airtable Setup tab displays the Markdown guide. **+ Add movie** opens the Airtable form in a new tab. Submissions go to Airtable and do not sync back to the static list or CSV. **Add to this browser only** saves rows in the current browser only. Download the CSV to export the full list, including your additions. Clearing site data removes locally saved rows.
