"""Edge/Playwright regression checks for offline WebGL recovery and static previews."""
from pathlib import Path

from playwright.sync_api import sync_playwright


PROJECTS = Path(__file__).resolve().parents[2] / "Projects"
ORIGINALS = ("Juggleboard", "Tracks", "Newton", "Puzzle", "Domino-Board/Originals")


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
    for folder in (*ORIGINALS, "Finger-Cascade", "Flip-Flop", "HEXA-Parcours", "HEXA-Mini", "Tower",
                   "Crossweave", "Step-Key", "Three-Gear-Cascade", "Twin-Tides"):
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
        if folder in ORIGINALS:
            assert not page.locator("main :is(button,input,select):visible").count(), folder
    page.close()
    assert not errors, errors


def check_originals(browser):
    """Exercise the controls actually offered by each drawing viewer."""
    page = browser.new_page(viewport={"width": 1040, "height": 720})
    errors = []
    page.on("pageerror", lambda error: errors.append((page.url, str(error))))
    for folder in ORIGINALS:
        page.goto((PROJECTS / folder / "Review.html").as_uri())
        page.wait_for_function("renderer && renderer.info.render.calls > 0", timeout=8000)
        assert page.locator("#fallback").is_hidden(), folder
        assert not page.locator("#cord,#height,#level,#pos,#pullControls").count(), folder
        for mode in ("flat", "studio"):
            button = page.locator(f'[data-lighting="{mode}"]')
            button.click()
            assert button.get_attribute("aria-pressed") == "true"
        if folder in ("Juggleboard", "Tracks"):
            assert not page.locator("#top,#side,#persp").count()
            page.locator("#play").click()
            assert page.locator("#play").inner_text() == "Stop pattern"
            if folder == "Tracks":
                for view in ("single", "five", "trio"):
                    page.select_option("#mode", view)
                    assert page.locator("#play").inner_text() == "Play pattern"
            page.locator("#show").uncheck()
            assert page.locator("#play").is_disabled()
        elif folder == "Newton":
            assert not page.locator("#mode,#top,#side,#persp").count()
            assert page.locator("#assembly option").all_text_contents() == [
                "Whole frame", "Top panel", "Side panel A", "Side panel B"
            ]
            for mode in ("studio", "flat"):
                page.locator(f'[data-lighting="{mode}"]').click()
                before = page.evaluate("""() => ({
                    frame: renderer.info.render.frame,
                    heights: pairs.map(pair => pair.positive.mesh.position.z)
                })""")
                page.locator("#play").click()
                # Three.js resets the draw call count on every frame.
                page.wait_for_function("""({frame, heights}) =>
                    elapsed > 550 && renderer.info.render.frame > frame + 1 &&
                    pairs.every((pair, i) => Math.abs(pair.positive.mesh.position.z - heights[i]) > 1)
                """, arg=before, timeout=8000)
                assert page.evaluate("""studio =>
                    display.camera === camera && renderer.shadowMap.enabled === studio &&
                    renderer.info.render.calls > 0 && pairs.length === 10 && pairs.every(pair =>
                        Math.abs(pair.positive.mesh.position.z + pair.negative.mesh.position.z - 848) < 1e-6)
                """, mode == "studio")
                page.locator("#play").click()
            for panel in ("1", "2", "3"):
                page.select_option("#assembly", panel)
                assert page.locator("#play").is_disabled()
                assert page.evaluate("""panel => {
                    const shown = items.filter(item => item.mesh.visible);
                    return shown.length > 0 && shown.every(item => item.shift.z === panel);
                }""", int(panel))
            page.locator("#full").click()
            assert page.locator("#play").is_enabled()
        else:
            if folder == "Puzzle":
                assert page.locator("#split").is_visible()
                page.select_option("#mode", "sheet0")
                assert page.locator("#split").is_hidden()
            else:
                page.select_option("#mode", "Plates")
                assert not page.locator("#split").count()
            page.locator("#top").click()
        page.locator("#reset").click()
        page.locator('a[href="Notes.html"]').first.click()
        assert page.locator('a[aria-current="page"][href="Notes.html"]').is_visible()
    page.close()
    assert not errors, errors


def check_automata(browser):
    page = browser.new_page(viewport={"width": 1000, "height": 700})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    for folder, mode in (("Step-Key", "drive"), ("Three-Gear-Cascade", "guide"),
                         ("Crossweave", "open"), ("Twin-Tides", "guide")):
        page.goto((PROJECTS / folder / "Review.html").as_uri())
        assert page.evaluate("renderer && renderer.info.render.calls > 0"), folder
        page.locator("#path").evaluate("""slider => {
            slider.value = slider.max;
            slider.dispatchEvent(new Event('input'));
        }""")
        assert page.locator("#path").input_value() == "10000", folder
        page.select_option("#count", "1")
        page.locator(f'[data-mode="{mode}"]').click()
        # A visible moving part carries its group in the same order as the assembly.
        groups = page.evaluate("""() => {
            const objects = scene.children.find(obj => obj.isGroup).children;
            return [...new Set(data.parts.map((part, i) => objects[i].visible && part[3])
                .filter(name => /^(ball|carrier|counter)/.test(name)))];
        }""")
        assert len(groups) == 1 and groups[0].endswith("0"), (folder, groups)
        if folder in ("Crossweave", "Twin-Tides"):
            visible = """() => {
                const objects = scene.children.find(obj => obj.isGroup).children;
                return data.parts.filter((_, i) => objects[i].visible).map(part => part[0]);
            }"""
            parts = page.evaluate(visible)
        if folder == "Twin-Tides":
            assert parts.count("Star") == 2 and parts.count("Sleeve") == 1
            assert "Hull" not in parts and "Rainier" not in parts
            page.locator('[data-mode="open"]').click()
            parts = page.evaluate(visible)
            assert parts.count("Runner") == 1 and "Star" in parts and "WaterEdge" not in parts
            page.locator('[data-mode="drive"]').click()
            assert page.evaluate(visible).count("TimingWheel") == 2
        if folder == "Crossweave":
            assert "Star" not in parts and "Window" not in parts
            assert {"GuideFence", "IslandL", "IslandR", "Runner", "Counter"} <= set(parts)
        page.locator('[data-mode="case"]').click()
        if folder == "Crossweave":
            assert page.evaluate(visible).count("Star") == 2
        if folder == "Twin-Tides":
            for count in (1, 3, 5):
                page.select_option("#count", str(count))
                parts = page.evaluate(visible)
                assert parts.count("Hull") == count and parts.count("Pin") == count
                assert {"Rainier", "StHelens", "Shore", "WaterEdge"} <= set(parts)
        assert page.locator("#closest").is_visible() == (folder == "Three-Gear-Cascade")
        if folder == "Three-Gear-Cascade":
            page.locator("#closest").click()
            assert page.locator("#hand").is_checked()
            assert int(page.locator("#path").input_value()) % 2000 == 1000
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
        check_originals(browser)
        check_automata(browser)
        check_restore(browser)
        browser.close()
        print("Static previews, original drawings, automata controls and WebGL recovery passed.")
