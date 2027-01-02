"""Check the published paths under a Pages prefix, without a network or server."""
from pathlib import Path
from urllib.parse import unquote, urlsplit
from playwright.sync_api import sync_playwright

SITE = Path(__file__).resolve().parents[1] / "site"
ROOT = "https://example.test/CNC-Designs/"


def verify(browser):
    page = browser.new_page(viewport={"width": 1330, "height": 900})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("requestfailed", lambda r: errors.append(r.url))

    def local(route):
        url = route.request.url
        assert url.startswith(ROOT), url
        path = (SITE / unquote(urlsplit(url[len(ROOT):]).path)).resolve()
        if path.is_dir():
            path /= "index.html"
        assert path.is_relative_to(SITE) and path.is_file(), path
        route.fulfill(path=path)

    page.route("**/*", local)
    page.set_default_timeout(15000)

    def visit(path):
        page.goto(ROOT + path)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"), path

    visit("")
    page.locator("nav a", has_text="Learn").click()
    assert page.locator(".gameCover").evaluate("a=>a.href") == ROOT+"workshop/#track"
    page.select_option("#piece", "domino")
    page.select_option("#players", "1")
    assert page.is_visible("#noGames")
    page.click("#clear")
    page.select_option("#piece", "track")
    page.click("#language")
    assert page.locator("html").get_attribute("lang") == "de"
    assert page.input_value("#piece") == "track"
    assert page.locator('nav [aria-current="page"]').evaluate("a=>a.href") == ROOT+"spielen/"
    assert page.locator(".gameCover").evaluate("a=>a.href") == ROOT+"workshop/?lang=de#track"
    page.click('#echo a[href*="workshop"]')
    page.wait_for_selector("[data-op=take]")
    assert page.locator("[data-op=take]").inner_text().endswith("€355")
    page.click("[data-op=take]")
    page.wait_for_selector("[data-op=share]")
    assert page.inner_text("#count") == "3"
    page.click("#language")
    page.wait_for_selector("[data-op=share]")
    assert page.inner_text("#count") == "3"
    page.click('[data-index="1"] [data-op=edit]')
    page.click('[data-val="true"]')
    page.click('[data-val="colour"]')
    page.click('[data-val="Coral"]')
    page.click('[data-val="engraved"]')
    page.click('[data-op=add]')
    page.wait_for_selector("#panel .warning")
    assert "1–2, 2–3" in page.inner_text("#panel .warning")
    page.click('[data-index="1"] [data-op=finish]')
    assert page.evaluate("items.every(o=>o.shade==='Coral'&&o.coat==='colour')")
    assert page.evaluate("items.filter(o=>o.magnet).length===1 && items[0].mark==='none'")
    assert page.inner_text(".sum b:last-child") == "€453"
    page.click("[data-op=share]")
    link = page.input_value("#shareTools input")
    assert link.startswith(ROOT+"workshop/#s1-") and page.is_visible(".qr svg")
    assert page.evaluate("decodeSet('030000')===null && decodeSet('999999')===null")
    page.evaluate("window.print=()=>window.printReady=true")
    page.click("[data-op=print]")
    page.wait_for_function("window.printReady")
    assert page.locator("#sheet tbody tr").count() == 3
    assert page.locator("#sheet img").evaluate("img=>img.naturalWidth>100")
    assert "€453" in page.text_content("#sheet")
    page.evaluate("document.getElementById('sheet').hidden=false")
    assert page.pdf(format="A4").startswith(b"%PDF")
    page.reload()
    page.click('[data-index="0"] [data-op=remove]')
    page.goto(link)
    page.wait_for_selector('[data-op=take]')
    assert page.inner_text("#count") == "2"
    assert page.evaluate("trial.length===3 && trial[1].magnet && trial[1].mark==='engraved'")
    page.click('[data-op=take]')
    page.wait_for_selector('[data-op=share]')
    assert page.inner_text("#count") == "5"
    page.goto(ROOT+"workshop/#s1-777")
    page.wait_for_selector("#panel h1:has-text('incomplete')")
    assert page.inner_text("#count") == "5"
    for width in (375, 320):
        page.set_viewport_size({"width":width, "height":810})
        for path in ("", "about/", "learn/", "spielen/", "cord-tracks/", "workshop/?lang=de"):
            visit(path)
        for key in ("track", "board", "features", "set", "try-trio", "home"):
            visit("workshop/?lang=de#"+key)
            page.wait_for_function("key=>location.hash==='#'+key",arg=key)
            if key in ("track", "board"):
                download=page.locator(".make [download]").get_attribute("href")
                assert download.startswith(ROOT)
                assert (SITE/download[len(ROOT):]).is_file()
    page.click("[data-layout=split]")
    assert page.locator("#stationMap img:visible").count() == 3
    # Older saved sets had no sharing limit. Keep all pieces editable until
    # the user reduces the set to a size accepted by the link decoder.
    page.evaluate("localStorage.setItem(storage, JSON.stringify(Array(49).fill(base('track'))))")
    visit("workshop/#set")
    assert page.locator("#panel .saved").count() == 49
    assert page.locator('[data-op=share], a[href^="mailto:"]').count() == 0
    assert "48 pieces" in page.inner_text("#panel .warning")
    with page.expect_download() as download:
        page.click("[data-op=download]")
    summary = download.value.path().read_text(encoding="utf8")
    assert "49. Tracks" in summary and "#s1-" not in summary
    page.click('[data-index="0"] [data-op=remove]')
    assert page.inner_text("#count") == "48"
    page.click("[data-op=share]")
    assert page.evaluate("decodeSet(el('shareTools').querySelector('input').value.split('#s1-')[1]).length") == 48
    assert not errors, errors
    page.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge",args=["--enable-unsafe-swiftshader"])
        verify(browser)
        browser.close()
        print("Games, workshop, links, printing, language switch and narrow layouts passed.")
