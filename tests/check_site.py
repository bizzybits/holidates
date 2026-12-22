"""Run from the project root with Playwright and Chromium installed."""
import csv
from pathlib import Path
from playwright.sync_api import sync_playwright

site = Path("site")
csv_name = "holiday-romcom-watchlist.csv"
assert (site / csv_name).read_bytes() == Path(csv_name).read_bytes()
assert (site / "AIRTABLE-SETUP-GUIDE.md").read_bytes() == Path("AIRTABLE-SETUP-GUIDE.md").read_bytes()
with Path(csv_name).open(encoding="utf-8", newline="") as source:
    records = list(csv.DictReader(source))
assert len(records) == len({(r["Title"], r["Year"]) for r in records}) == 198
assert all(not any(list(r.values())[4:]) for r in records)
assert "airtable.com/app" not in (site / "index.html").read_text()
assert "window.HOLIDATES_FORM_URL = \"\";" in (site / "config.js").read_text()

valid = "https://airtable.com/appEXAMPLE/pagEXAMPLE/form"
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for url in ("", valid, "https://airtable.com.example.org/appX/pagY/form"):
        page = browser.new_page()
        if url:
            page.route("**/config.js", lambda route: route.fulfill(
                content_type="application/javascript",
                body=f'window.HOLIDATES_FORM_URL = "{url}";'))
        page.goto((site / "index.html").resolve().as_uri())
        page.wait_for_selector("#rows tr")
        assert page.locator("#rows tr").count() == len(records)
        assert page.locator("#rows a[href^='https://www.imdb.com/find/']").count() == len(records)
        assert page.is_visible("#localAdd")
        assert page.is_visible("#add") == (url == valid)
        if url == valid:
            assert page.get_attribute("#add", "href") == valid
        page.close()
    browser.close()
print("Starter data and Airtable configuration checks passed")
