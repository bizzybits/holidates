# holidates
holiday movies!

[Browse the watchlist](https://holiday-romcom-watchlist.hivecodes.app/) or import the [198-movie CSV](holiday-romcom-watchlist.csv) using the [Airtable setup guide](AIRTABLE-SETUP-GUIDE.md).

Keep family ratings and viewing history in Airtable. The CSV is a blank template for tracking.

## Rebuild the site

From the repository root, run these commands with Python 3. No extra packages are required.

```sh
python3 build/make_site.py
cp holiday-romcom-watchlist.csv AIRTABLE-SETUP-GUIDE.md site/
```

Open `site/index.html` to preview the watchlist.
