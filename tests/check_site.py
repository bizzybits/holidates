"""Run from the project root with Playwright and Chromium installed."""
import csv
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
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
assert "HOLIDATES_FORM_URL" not in (site / "config.js").read_text()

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
        assert page.inner_text("#count") == "0 total"
        assert page.locator('[role=tab]').evaluate_all("tabs => tabs.map(t => t.id)") == ["watchedTab", "listTab", "setupTab"]
        page.press("#watchedTab", "ArrowRight")
        assert page.get_attribute("#listTab", "aria-selected") == "true"
        page.press("#listTab", "Home")
        assert page.get_attribute("#watchedTab", "aria-selected") == "true"
        page.click("#listTab")
        page.wait_for_selector("#rows tr")
        assert page.inner_text("#count") == f"{len(records)} total"
        assert not page.locator('#rows input[type=checkbox], #rows .watched').count()
        assert "Watched" not in page.locator("thead th").all_text_contents()
        assert page.locator("#rows tr").count() == len(records)
        assert page.locator("#rows a[href^='https://www.imdb.com/find/']").count() == len(records)
        assert page.locator("#rows img, #rows .poster").count() == 0
        assert not page.locator("#localAdd, #movie, [data-move], #rows button").count()
        assert "Elizabeth and Diego Present" in page.locator("header").text_content()
        assert "Family movie night" not in page.locator("header").text_content()
        assert page.inner_text("header .sub") == "We love watching holiday rom coms and want to share our list with you! Love you!"

        def load_records(items):
            page.evaluate("items => displayMovies(items)", items)
            assert not page.locator("#rows input, #rows button, [data-move]").count()

        def example(year, rating=0):
            return dict(t="Christmas in Connecticut", y=int(year), watched=True, rating=rating)

        assert not page.locator("#add, a[href*=airtable][href*=form]").count()
        assert not page.is_visible("#ask")
        assert not page.locator("[data-rate], #ratingForm").count()
        if url:
            page.fill("#q", "Christmas in Connecticut")
            row = page.locator("#rows tr").first
            year = row.locator(".y").inner_text()
            load_records([example(year)])
            page.click("#watchedTab")
            assert not page.locator('#rows input[type=checkbox], #rows .watched').count()
            assert "Watched" not in page.locator("thead th").all_text_contents()
            assert row.locator(".rating").inner_text() == "—"
            assert not row.locator(".rating a, [data-rate], .filled").count()
            load_records([example(year, 4)])
            assert row.locator(".filled").count() == 4
            assert not row.locator(".rating a, [data-rate]").count()
            assert not page.locator("#add, a[href*=airtable][href*=form]").count()
        if not url:
            page.fill("#q", "Christmas in Connecticut")
            rows = page.locator("#rows tr")
            assert rows.count() == 2
            assert page.inner_text("#count") == f"{len(records)} total"
            movie = rows.first
            year = movie.locator(".y").inner_text()
            load_records([example(year)])
            assert rows.count() == 1 and movie.locator(".y").inner_text() != year
            assert not movie.locator(".filled").count()
            page.click("#watchedTab")
            assert rows.count() == 1 and movie.locator(".y").inner_text() == year
            assert not movie.locator("img, .poster, [data-rate]").count()
            assert page.inner_text("#watchedCount") == "1"
            for score in range(1, 6):
                load_records([example(year, score)])
                assert movie.locator(".filled").count() == score
            page.set_viewport_size({"width": 375, "height": 812})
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
            load_records([example(year)])
            assert not movie.locator(".filled").count()
            load_records([])
            assert rows.count() == 0 and page.is_visible("#empty")
            page.click("#resetView")
            assert rows.count() == len(records)
            page.fill("#q", "not-a-real-film-xyzzz")
            assert page.is_visible("#empty")
            page.click("#resetView")
            assert rows.count() == len(records)
            samples = [example(year, 2), dict(t="A new movie", y=2027, watched=True, rating=4)]
            load_records(samples)
            assert not page.is_visible("#ratingHeading")
            assert not rows.locator(".rating, [data-rate]").count()
            assert page.inner_text("#movieTotal") == str(len(records)+1)
            assert page.locator(".stat b").last.inner_text().endswith("2027")
            page.click("#watchedTab")
            assert rows.count() == 2
            assert movie.locator(".filled").count() == 4
            assert rows.last.locator(".filled").count() == 2
            assert rows.last.locator(".t span").inner_text() == "Christmas in Connecticut"
            for item in samples:
                item["watched"] = False
            load_records(samples)
            assert rows.count() == 0
            page.click("#setupTab")
            with page.expect_download() as download:
                page.click("#csv")
            with download.value.path().open(encoding="utf-8", newline="") as f:
                assert all(not r["Rating"] for r in csv.DictReader(f))
        assert not any("metahub.space" in url for url in requests)
        page.close()
    # Simulate the server feed and a return from Airtable without contacting it.
    page = browser.new_page(viewport={"width":375, "height":812})
    current = [dict(t="Example", y=2024, watched=True, rating=3)]
    def serve(route):
        path = urlsplit(route.request.url).path
        if path == "/config.js":
            return route.fulfill(content_type="application/javascript",
                body=f'window.HOLIDATES_FORM_URL="{valid}";window.HOLIDATES_LIVE=true;window.HOLIDATES_AGENT=true;')
        if path == "/api/recommendations":
            assert route.request.method == "POST"
            query = route.request.post_data_json["query"]
            if query == "Surprise me":
                return route.fulfill(json=[dict(title="The Santa Clause", year=1994, reason="<b>Reindeer</b>")])
            return route.fulfill(json=[]) if query == "none" else route.fulfill(status=429)
        if path == "/api/movies":
            assert route.request.method == "GET"
            return route.fulfill(json=current) if current else route.fulfill(status=503)
        if path == "/":
            return route.fulfill(path=site/"index.html")
        return route.fulfill(status=404)
    page.route("https://movies.test/**", serve)
    page.goto("https://movies.test/")
    page.wait_for_selector("#rows .filled")
    assert page.locator("#rows .filled").count() == 3
    assert not page.locator("#rows button, #rows input, #localAdd").count()
    assert not page.locator("#add").count()
    page.click("#ask summary")
    page.click(".ideas button:first-child")
    page.click("#suggest .btn")
    page.wait_for_selector("#picks article")
    assert "<b>Reindeer</b>" in page.inner_text("#picks")
    assert not page.locator("#picks b").count()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    for query, expected in [("none", "No confirmed"), ("limit", "Hourly")]:
        page.fill("#mood",query)
        page.click("#suggest .btn")
        page.wait_for_function("msg => document.querySelector('#suggestStatus').textContent.includes(msg)",arg=expected)
        assert not page.locator("#picks article").count()
    assert page.eval_on_selector(".tablewrap", "e => e.scrollWidth <= e.clientWidth")
    page.reload()
    page.wait_for_selector("#rows .filled")
    assert page.locator("#rows .filled").count() == 3
    current.append(dict(t="Operation Christmas Drop", y=2020, watched=True, rating=5))
    page.evaluate("window.dispatchEvent(new Event('focus'))")
    page.wait_for_function("document.querySelectorAll('#rows tr').length === 2")
    assert page.locator("#rows tr").first.locator(".filled").count() == 5
    assert page.inner_text("#movieTotal") == str(len(records)+1)
    current.clear()
    page.evaluate("syncMovies()")
    assert "unavailable" in page.inner_text("#status")
    assert page.locator("#rows tr").count() == 2
    page.close()
    with TemporaryDirectory() as temp:
        stage = Path(temp) / "site"
        shutil.copytree(site, stage)
        for score in (3, 5):
            (stage / "config.js").write_text(
                'window.HOLIDATES_MOVIES = [{t:"Operation Christmas Drop",y:2020,'
                f'watched:true,rating:{score}}}];'
            )
            subprocess.run([sys.executable, "build/embed_config.py", stage], check=True)
            page = browser.new_page()
            page.route("**/config.js", lambda route: route.abort())
            page.goto((stage / "index.html").as_uri())
            assert page.inner_text("#watchedCount") == "1"
            assert page.locator("#rows .filled").count() == score
            assert not page.locator("#rows .rating a").count()
            assert not page.locator("#add").count()
            page.close()
        assert (stage / "index.html").read_text().count("window.HOLIDATES_MOVIES =") == 1
    fallback = browser.new_page(java_script_enabled=False)
    fallback.goto((site / "index.html").resolve().as_uri())
    assert fallback.locator("#rows tr").count() == len(records)
    assert fallback.locator("#rows tr").first.is_visible()
    assert fallback.locator("#rows img, #rows .poster").count() == 0
    browser.close()
print("Starter data and Airtable configuration checks passed")
