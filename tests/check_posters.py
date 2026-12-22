"""Check the regular build, a deployed URL, or an optional local poster build."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

url = sys.argv[1] if len(sys.argv) > 1 else Path("site/index.html").resolve().as_uri()
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(color_scheme="dark", device_scale_factor=2)
    if "--offline" in sys.argv:
        page.route("https://images.metahub.space/**", lambda route: route.abort())
    page.route("**/winter.css", lambda route: route.abort())
    page.goto(url)
    notice = page.get_by_text("Continue to the app")
    if notice.count():
        notice.first.click()
    page.wait_for_selector("#rows .movieTitle img")
    images = page.locator("#rows .poster img")
    assert images.count() == 199
    if "--offline" in sys.argv:
        assert images.evaluate_all("imgs => imgs.every(i => i.getAttribute('src').startsWith('posters/'))")
    if "--offline" in sys.argv and url.startswith("file:"):
        images.evaluate_all("imgs => Promise.all(imgs.map(i => { i.loading = 'eager'; return i.decode() }))")
    for width in (1280, 961, 375, 320):
        page.set_viewport_size({"width":width, "height":500})
        page.locator(".tablewrap").evaluate("e => e.scrollIntoView()")
        page.wait_for_function("document.querySelector('#rows .poster img')?.naturalWidth > 0")
        assert page.eval_on_selector(".tablewrap", "e => e.scrollWidth <= e.clientWidth")
        assert page.locator(".movieTitle").evaluate_all("""items => items.every(item => {
            const [poster,title] = [...item.children].map(e => e.getBoundingClientRect());
            return title.left > poster.right &&
              Math.abs(title.top + title.height/2 - poster.top - poster.height/2) < 1;
        })""")
        if width == 961:
            page.locator("#rows tr").first.screenshot(path="/tmp/holidates-dark-row.png")
    page.fill("#q", "A Biltmore Christmas")
    page.locator("#rows input").click()
    page.click("#watchedTab")
    page.wait_for_function("document.querySelector('#rows .poster img')?.naturalWidth > 0")
    assert page.locator("#rows tr").count() == 1
    browser.close()
print("Poster alignment and loading passed")
