"""Edge/Playwright regression checks for offline WebGL recovery and static previews."""
from pathlib import Path

from playwright.sync_api import sync_playwright


PROJECTS = Path(__file__).resolve().parents[2] / "Projects"


def check_previews(browser):
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append((page.url, str(error))))
    page.add_init_script("""
        const get = HTMLCanvasElement.prototype.getContext;
        HTMLCanvasElement.prototype.getContext = function(type, ...args) {
            return type.includes("webgl") ? null : get.call(this, type, ...args);
        };
    """)
    for folder in ("Finger-Cascade", "Flip-Flop", "Hexa", "Tower"):
        page.goto((PROJECTS / folder / "Review.html").as_uri())
        assert page.locator("#fallback").is_visible(), folder
        assert page.locator("#fallback").evaluate("img => img.naturalWidth > 0"), folder
        page.keyboard.down("Shift")
        page.mouse.move(260, 260)
        page.mouse.down()
        page.mouse.move(340, 310, steps=2)
        page.mouse.up()
        page.keyboard.up("Shift")
        assert page.locator(".display-tools").is_hidden()
    page.close()
    assert not errors, errors


def check_restore(browser):
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto((PROJECTS / "Marble-Plate/Review.html").as_uri())
    page.wait_for_function("renderer.info.render.calls > 0")
    # Restore a real context and count renders after Three.js has resumed.
    page.evaluate("""() => {
        const canvas = renderer.domElement;
        const ext = renderer.getContext().getExtension("WEBGL_lose_context");
        const render = renderer.render.bind(renderer);
        let lost = false;
        renderer.render = (...args) => {
            render(...args);
            if (lost && !renderer.getContext().isContextLost())
                window.drawn = renderer.info.render.calls > 0;
        };
        canvas.addEventListener("webglcontextlost", () => {
            lost = true;
            setTimeout(() => ext.restoreContext(), 100);
        }, {once: true});
        ext.loseContext();
    }""")
    page.wait_for_function("window.drawn === true", timeout=8000)
    assert not errors, errors
    page.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", headless=True)
        check_previews(browser)
        check_restore(browser)
        browser.close()
        print("Static previews and WebGL recovery passed.")
