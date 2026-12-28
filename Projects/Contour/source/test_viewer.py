"""Browser regression checks for the offline viewer. Requires Playwright and Edge."""

from pathlib import Path

from playwright.sync_api import sync_playwright


def grab(page, index):
    x, y = page.evaluate(
        """index => {
        const l = viewer.project.lanes[index], p = viewer.project.proj(l, l.x, true);
        const box = viewer.canvas.getBoundingClientRect();
        return [box.left + box.width/2 + p.x, box.top + box.height/2 + p.y];
    }""",
        index,
    )
    page.mouse.move(x, y)
    page.mouse.down()
    assert page.evaluate(
        "i => [...viewer.navigation.pointers.values()].some(d => d.l === viewer.project.lanes[i])", index
    )


def check_panels(page):
    # A ray along the spindle should pass through the slots at each roller centre.
    # A second ray above it must hit both panels, including when reversed.
    assert page.evaluate("""() => viewer.project.lanes.every(l => {
        const {T} = viewer, {height} = viewer.project;
        const panels = [l.face, l.panel];
        if (!panels.every(p => Math.abs(new T.Box3().setFromObject(p).min.z - 14) < .01))
            return false;
        for (const fraction of [0, .25, .5, .75, 1]) {
            const x = fraction * l.q.travel;
            const z = 80 + height({...l, x});
            const origin = l.root.localToWorld(new T.Vector3(x - l.q.travel/2, -180, z));
            const test = new T.Raycaster(origin, new T.Vector3(0, 1, 0));
            if (test.intersectObjects(panels).length) return false;
            test.ray.origin.z += 28;
            if (!panels.every(p => test.intersectObject(p).length)) return false;
        }
        return true;
    })""")


def main():
    root = Path(__file__).resolve().parents[1]
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport={"width": 1360, "height": 880})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto((root / "Review.html").as_uri())
        page.wait_for_selector("#go1")
        assert page.locator(".pages [aria-current=page]").inner_text() == "Inspect"
        grab(page, 1)
        page.select_option("#setup", "compact")
        assert page.evaluate("viewer.navigation.pointers.size === 0")
        page.mouse.move(400, 400)
        page.mouse.up()
        grab(page, 0)
        page.mouse.wheel(0, -120)
        page.wait_for_function("viewer.orbit.zoom > 1")
        assert page.evaluate("viewer.navigation.pointers.size === 0")
        page.mouse.up()
        for pair in ("smallPair", "largePair"):
            page.select_option("#setup", pair)
            page.click("#opposite")
            check_panels(page)
            page.click("#flip1")
            check_panels(page)
        page.locator(".pages a").last.click()
        assert page.locator(".pages [aria-current=page]").inner_text() == "Design notes"
        assert not page.locator("canvas,script").count()
        assert page.locator("#files a[download]").count() == 38
        assert not errors, errors
        browser.close()
        print("Navigation, downloads, drag cancellation and both slopes passed.")


if __name__ == "__main__":
    main()
