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
assert len(records) == len({(r["Title"], r["Year"]) for r in records}) == 199
assert any(r["Title"] == "Operation Christmas Drop" and r["Year"] == "2020" for r in records)
assert all(not any(list(r.values())[4:]) for r in records)
assert "airtable.com/app" not in (site / "index.html").read_text()
assert "window.HOLIDATES_FORM_URL = \"\";" in (site / "config.js").read_text()

valid = "https://airtable.com/appEXAMPLE/pagEXAMPLE/form"
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for url in ("", valid, "https://airtable.com.example.org/appX/pagY/form"):
        page = browser.new_page()
        # The list and tracking must work even when the remote host is offline.
        page.route("https://images.metahub.space/**", lambda route: route.abort())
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
        assert page.locator("#rows .poster").count() == len(records)
        page.locator("#rows .poster").first.scroll_into_view_if_needed()
        page.wait_for_function("!document.querySelector('#rows .poster').querySelector('img')")
        if not url:
            page.fill("#q", "Christmas in Connecticut")
            rows = page.locator("#rows tr")
            assert rows.count() == 2
            movie = rows.first
            year = movie.locator(".y").inner_text()
            movie.locator("input").click()
            assert rows.count() == 1 and movie.locator(".y").inner_text() != year
            assert not movie.locator("input").is_checked()
            assert movie.locator(".filled").count() == 0
            page.click("#watchedTab")
            assert rows.count() == 1 and movie.locator(".y").inner_text() == year
            assert movie.locator(".poster").is_visible()
            assert page.inner_text("#watchedCount") == "1"
            for score in range(1, 6):
                movie.locator(f"[data-rating='{score}']").click()
                assert movie.locator(".filled").count() == score
            page.click("#listTab")
            page.fill("#q", "Christmas in Connecticut")
            assert rows.count() == 1
            assert not rows.last.locator("input").is_checked()
            assert rows.last.locator(".filled").count() == 0
            page.reload()
            assert rows.count() == len(records) - 1
            page.click("#watchedTab")
            page.set_viewport_size({"width": 375, "height": 812})
            page.fill("#q", "Christmas in Connecticut")
            assert movie.locator("input").is_checked()
            assert movie.locator(".filled").count() == 5
            assert page.eval_on_selector(".tablewrap", "e => e.scrollWidth <= e.clientWidth")
            page.click("#setupTab")
            with page.expect_download() as download:
                page.click("#csv")
            with download.value.path().open(encoding="utf-8", newline="") as f:
                tracked = [r for r in csv.DictReader(f) if r["Watched"] or r["Rating"]]
            assert len(tracked) == 1
            assert (tracked[0]["Title"], tracked[0]["Year"]) == ("Christmas in Connecticut", year)
            assert (tracked[0]["Watched"], tracked[0]["Rating"]) == ("1", "5")
            page.click("#watchedTab")
            movie.locator("[data-rating='5']").click()
            assert movie.locator(".filled").count() == 0
            assert movie.locator("input").is_checked()
            movie.locator("input").click()
            assert rows.count() == 0 and page.is_visible("#empty")
            page.click("#resetView")
            assert rows.count() == len(records)
            page.fill("#q", "not-a-real-film-xyzzz")
            assert page.is_visible("#empty")
            page.click("#resetView")
            assert rows.count() == len(records)
            movie.locator("[data-rating='2']").click()
            movie.locator("input").click()
            movie.locator("[data-rating='4']").click()
            movie.locator("input").click()
            page.click("#watchedTab")
            assert rows.count() == 2
            assert movie.locator(".filled").count() == 4
            assert rows.last.locator(".filled").count() == 2
            movie.locator("input").click()
            movie.locator("input").click()
            page.click("#listTab")
            assert movie.locator(".filled").count() == 2
            movie.locator("[data-rating='2']").click()
            rows.nth(1).locator("[data-rating='4']").click()
            page.reload()
            assert not page.locator("#rows :checked, #rows .filled").count()
            page.click("#localAdd")
            page.fill("[name=title]", "A new movie")
            page.fill("[name=year]", "2027")
            page.click("#movie button.btn:not(.ghost)")
            assert page.inner_text("#movieTotal") == str(len(records) + 1)
            assert page.locator(".stat b").last.inner_text().endswith("2027")
            page.locator("#rows tr").first.locator("[data-rating='3']").click()
            page.reload()
            assert page.locator(".stat b").first.inner_text() == str(len(records) + 1)
            assert page.locator("#rows tr").first.locator(".filled").count() == 3
        page.close()
    fallback = browser.new_page(java_script_enabled=False)
    fallback.route("https://images.metahub.space/**", lambda route: route.abort())
    fallback.goto((site / "index.html").resolve().as_uri())
    assert fallback.locator("#rows tr").count() == len(records)
    assert fallback.locator("#rows tr").first.is_visible()
    posters = fallback.locator("#rows .poster img[loading=lazy][referrerpolicy=no-referrer]")
    assert len(set(posters.evaluate_all("imgs => imgs.map(img => img.src)"))) == len(records)
    browser.close()
print("Starter data and Airtable configuration checks passed")
