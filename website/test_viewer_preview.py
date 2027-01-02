"""Hold the hosted model scripts until the browser has painted the still image."""
from pathlib import Path
from urllib.parse import unquote, urlsplit

from playwright.sync_api import sync_playwright


SITE = Path(__file__).resolve().parents[1] / "site"


def check(browser, folder, width, *, webgl=True, interrupt=False):
    page = browser.new_page(viewport={"width": width, "height": 810})
    errors = []
    waiting = []
    hold = True

    def serve(route):
        path = (SITE / unquote(urlsplit(route.request.url).path).lstrip("/")).resolve()
        assert path.is_relative_to(SITE)
        if hold and path.suffix == ".js":
            waiting.append((route, path))
        else:
            route.fulfill(path=path)

    page.on("pageerror", lambda error: errors.append(str(error)))
    page.route("https://preview.test/**", serve)
    if not webgl:
        page.add_init_script("HTMLCanvasElement.prototype.getContext = () => null")
    page.goto(f"https://preview.test/files/{folder}/Review.html", wait_until="commit")
    image = page.locator("#fallback")
    canvas = page.locator("#canvas")
    image.wait_for()
    page.wait_for_function("document.getElementById('fallback').naturalWidth > 0")
    assert waiting and canvas.is_hidden()
    assert page.locator("#preview-status").is_visible()
    assert page.locator('a[href="Notes.html"]').is_visible()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
    hold = False
    for route, path in waiting:
        if interrupt:
            route.abort()
        else:
            route.fulfill(path=path)
    page.wait_for_load_state()
    if interrupt:
        assert image.is_visible() and "Reload" in page.inner_text("#preview-status")
    else:
        page.locator("#preview-status").wait_for(state="detached")
        assert image.is_visible() != webgl and canvas.is_visible() == webgl
        if webgl:
            assert page.evaluate("viewer.renderer.info.render.calls > 0")
            page.locator("[data-lighting]").click()
            assert page.locator('[data-lighting="flat"]').is_visible()
    assert not errors, (folder, errors)
    page.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", args=["--enable-unsafe-swiftshader"])
        for project in ("Cord-Shop", "Cord-Tracks", "Domino-Board/R05"):
            check(browser, project, 1280)
            check(browser, project, 375)
            check(browser, project, 375, webgl=False)
            check(browser, project, 1280, interrupt=True)
            print(project, "preview, 3D handoff and fallback checks passed")
        browser.close()
