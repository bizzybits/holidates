from urllib.parse import parse_qs, urlsplit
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
        requests = []
        page.on("request", lambda request: requests.append(request.url))
        if url:
            page.route("**/config.js", lambda route: route.fulfill(
                content_type="application/javascript",
                body=f'window.HOLIDATES_FORM_URL = "{url}";'))
        page.goto((site / "index.html").resolve().as_uri())
        assert page.get_attribute("#watchedTab", "aria-selected") == "true"
        assert page.is_visible("#empty")
        assert page.locator('[role=tab]').evaluate_all("tabs => tabs.map(t => t.id)") == ["watchedTab", "listTab", "setupTab"]
        page.press("#watchedTab", "ArrowRight")
        assert page.get_attribute("#listTab", "aria-selected") == "true"
        page.press("#listTab", "Home")
        assert page.get_attribute("#watchedTab", "aria-selected") == "true"
        page.click("#listTab")
        page.wait_for_selector("#rows tr")
        assert not page.locator('#rows input[type=checkbox], #rows .watched').count()
        assert "Watched" not in page.locator("thead th").all_text_contents()
        assert page.locator("#rows tr").count() == len(records)
        assert page.locator("#rows a[href^='https://www.imdb.com/find/']").count() == len(records)
        assert page.locator("#rows img, #rows .poster").count() == 0
        assert page.is_visible("#localAdd")
        assert page.is_visible("#add") == (url == valid)
        if url == valid:
            assert page.get_attribute("#add", "href") == valid
        assert not page.locator("[data-rate], #ratingForm").count()
        if url:
            page.fill("#q", "Christmas in Connecticut")
            row = page.locator("#rows tr").first
            year = row.locator(".y").inner_text()
            row.locator("[data-move]").click()
            page.click("#watchedTab")
            assert not page.locator('#rows input[type=checkbox], #rows .watched').count()
            assert "Watched" not in page.locator("thead th").all_text_contents()
            link = row.locator("[data-rate]")
            assert link.count() == int(url == valid)
            if url == valid:
                target = urlsplit(link.get_attribute("href"))
                assert target._replace(query="").geturl() == valid
                assert parse_qs(target.query) == {"prefill_Title": ["Christmas in Connecticut"], "prefill_Year": [year]}
                assert link.get_attribute("target") == "_blank"
                assert not row.locator(".filled").count()
        if not url:
            page.fill("#q", "Christmas in Connecticut")
            rows = page.locator("#rows tr")
            assert rows.count() == 2
            movie = rows.first
            year = movie.locator(".y").inner_text()
            movie.locator("[data-move]").click()
            assert rows.count() == 1 and movie.locator(".y").inner_text() != year
            assert movie.locator("[data-move]").inner_text() == "Move to Watched"
            assert movie.locator(".filled").count() == 0
            page.click("#watchedTab")
            assert rows.count() == 1 and movie.locator(".y").inner_text() == year
            assert movie.locator("img, .poster").count() == 0
            assert page.inner_text("#watchedCount") == "1"
            # Simulate scores saved by the previous browser-only version.
            def rate(row, score):
                row.evaluate("""(row, score) => {
                    const movie = visibleMovies[row.sectionRowIndex];
                    saveTracking(movie, {watched: true, rating: Number(score)});
                }""", score)

            assert not movie.locator("[data-rate]").count()
            assert movie.locator(".filled").count() == 0
            for score in range(1, 6):
                rate(movie, score)
                assert movie.locator(".filled").count() == score
            page.click("#listTab")
            page.fill("#q", "Christmas in Connecticut")
            assert rows.count() == 1
            assert rows.last.locator("[data-move]").inner_text() == "Move to Watched"
            assert rows.last.locator(".filled").count() == 0
            page.reload()
            assert page.get_attribute("#watchedTab", "aria-selected") == "true"
            assert movie.locator(".filled").count() == 5
            page.click("#listTab")
            assert rows.count() == len(records) - 1
            page.click("#watchedTab")
            page.set_viewport_size({"width": 375, "height": 812})
            page.fill("#q", "Christmas in Connecticut")
            assert movie.locator("[data-move]").inner_text() == "Move to Watchlist"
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
            rate(movie, "")
            assert movie.locator(".filled").count() == 0
            assert movie.locator("[data-move]").inner_text() == "Move to Watchlist"
            movie.locator("[data-move]").click()
            assert rows.count() == 0 and page.is_visible("#empty")
            page.click("#resetView")
            assert rows.count() == len(records)
            page.fill("#q", "not-a-real-film-xyzzz")
            assert page.is_visible("#empty")
            page.click("#resetView")
            assert rows.count() == len(records)
            first_title = movie.locator(".t span").inner_text()
            movie.locator("[data-move]").click()
            movie.locator("[data-move]").click()
            page.click("#watchedTab")
            assert rows.count() == 2
            rate(movie, 2)
            rate(rows.last, 4)
            assert movie.locator(".filled").count() == 4
            assert rows.last.locator(".filled").count() == 2
            assert rows.last.locator(".t span").inner_text() == first_title
            movie.locator("[data-move]").click()
            movie.locator("[data-move]").click()
            page.click("#listTab")
            assert not page.is_visible("#ratingHeading")
            assert not rows.locator(".rating, [data-rate]").count()
            page.click("#setupTab")
            with page.expect_download() as download:
                page.click("#csv")
            with download.value.path().open(encoding="utf-8", newline="") as f:
                assert all(not r["Rating"] for r in csv.DictReader(f))
            page.click("#listTab")
            movie.locator("[data-move]").click()
            rows.first.locator("[data-move]").click()
            page.click("#watchedTab")
            assert movie.locator(".filled").count() == 4
            assert rows.last.locator(".filled").count() == 2
            rate(movie, "")
            rate(movie, "")
            assert not rows.locator(".filled").count()
            movie.locator("[data-move]").click()
            movie.locator("[data-move]").click()
            page.reload()
            assert not page.locator("#rows :checked, #rows .filled").count()
            page.click("#listTab")
            page.click("#localAdd")
            page.fill("[name=title]", "A new movie")
            page.fill("[name=year]", "2027")
            page.click("#movie button.btn:not(.ghost)")
            assert page.inner_text("#movieTotal") == str(len(records) + 1)
            assert page.locator(".stat b").last.inner_text().endswith("2027")
            movie.locator("[data-move]").click()
            page.click("#watchedTab")
            rate(movie, 3)
            page.reload()
            page.click("#watchedTab")
            assert page.locator(".stat b").first.inner_text() == str(len(records) + 1)
            assert page.locator("#rows tr").first.locator(".filled").count() == 3
        assert not any("metahub.space" in url for url in requests)
        page.close()
    fallback = browser.new_page(java_script_enabled=False)
    fallback.goto((site / "index.html").resolve().as_uri())
    assert fallback.locator("#rows tr").count() == len(records)
    assert fallback.locator("#rows tr").first.is_visible()
    assert fallback.locator("#rows img, #rows .poster").count() == 0
    browser.close()
print("Starter data and Airtable configuration checks passed")
