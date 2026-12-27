"""Edge/Playwright checks for shared navigation, project controls and WebGL recovery."""
import json
from math import isclose
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib

from playwright.sync_api import sync_playwright
from viewer_pages import BUILDER_FILES


PROJECTS = Path(__file__).resolve().parents[2] / "Projects"
with (PROJECTS.parent / "website/catalog.toml").open("rb") as source:
    CATALOG = tomllib.load(source)["project"]

ORIGINALS = ("Juggleboard", "Tracks", "Newton", "Puzzle", "Domino-Board/Originals")


def check_static(browser):
    """Rebuild and open an inspection-only project without a project script."""
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp) / "Sample"
        src = folder / "source"
        for name in BUILDER_FILES:
            (src / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(Path(__file__).parent / name, src / name)
        shutil.copyfile(PROJECTS / "Juggleboard/Overview.png", folder / "cover.png")
        (src / "viewer.json").write_text(json.dumps([dict(
            viewer="static", folder="Sample", image="cover.png", title="Sample",
            revision="R01", summary="Inspect the four faces."
        )]))
        (folder / "assembly.json").write_text(json.dumps({
            "meshes": {"part": [[[0,0,0],[1,0,0],[0,1,0],[0,0,1]],
                               [[0,2,1],[0,1,3],[1,2,3],[2,0,3]]]},
            "parts": [["part", "#cc8833", [[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]]]]
        }))
        (folder / "README.md").write_text("Sample")
        (folder / "sample.step").touch()
        subprocess.run([sys.executable, str(src / "viewer_pages.py")], check=True)
        page = browser.new_page()
        page.goto((folder / "Review.html").as_uri())
        assert page.evaluate("viewer.renderer.info.render.calls > 0")
        page.locator("canvas").press("+")
        assert page.evaluate("viewer.orbit.zoom > 1")
        page.locator("#reset").click()
        assert page.evaluate("viewer.orbit.zoom === 1")
        page.locator('.pages a[href="Notes.html"]').click()
        assert page.locator('a[download][href="sample.step"]').is_visible()
        page.close()


def check_navigation(browser):
    """Measure the projection actually sent to Three.js in each catalogue entry."""
    page = browser.new_page(viewport={"width": 1080, "height": 750})
    errors = []
    page.on("pageerror", lambda error: errors.append((page.url, str(error))))
    for project in CATALOG:
        folder = project["folder"]
        page.goto((PROJECTS / folder / "Review.html").as_uri())
        canvas = page.locator("canvas")
        assert "Shift + drag" in page.locator("footer").inner_text(), folder
        assert "Shift + arrow keys" in canvas.get_attribute("aria-label"), folder
        page.evaluate("""() => {
            const render = viewer.renderer.render.bind(viewer.renderer);
            viewer.renderer.render = (scene, camera) => {
                render(scene, camera);
                const {clientWidth:w, clientHeight:h} = viewer.renderer.domElement;
                const p = camera.position.clone().set(0,0,0).project(camera);
                window.projection = {x:p.x*w/2, y:-p.y*h/2, angle:camera.quaternion.toArray(),
                                     zoom:camera.projectionMatrix.elements[5]};
            };
        }""")
        page.locator('[data-lighting="flat"]').click()
        start = page.evaluate("window.projection")
        box = canvas.bounding_box()
        x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
        page.mouse.move(x, y)
        page.keyboard.down("Shift")
        page.mouse.down()
        page.mouse.move(x + 48, y - 25, steps=2)
        page.mouse.up()
        page.keyboard.up("Shift")
        moved = page.evaluate("window.projection")
        assert abs(moved["x"] - start["x"] - 48) < .01, folder
        assert abs(moved["y"] - start["y"] + 25) < .01, folder
        assert moved["angle"] == start["angle"] and isclose(moved["zoom"], start["zoom"]), folder
        page.locator('[data-lighting="studio"]').click()
        lit = page.evaluate("window.projection")
        for key in ("x", "y", "zoom"):
            assert isclose(lit[key], moved[key], abs_tol=1e-8), folder
        canvas.press("ArrowRight")
        assert page.evaluate("window.projection.angle") != start["angle"], folder
        canvas.press("+")
        zoomed = page.evaluate("window.projection")
        assert zoomed["zoom"] > moved["zoom"], folder
        for key, dx, dy in (("Right", 32, 0), ("Up", 32, -32), ("Left", 0, -32), ("Down", 0, 0)):
            canvas.press("Shift+Arrow" + key)
            panned = page.evaluate("window.projection")
            assert abs(panned["x"] - zoomed["x"] - dx) < .01, (folder, key)
            assert abs(panned["y"] - zoomed["y"] - dy) < .01, (folder, key)
            assert panned["angle"] == zoomed["angle"] and isclose(panned["zoom"], zoomed["zoom"]), folder
        page.locator("#reset").click()
        restored = page.evaluate("window.projection")
        assert abs(restored["x"] - start["x"]) < .01, folder
        assert abs(restored["y"] - start["y"]) < .01, folder
        assert not errors, errors
    page.close()
    print(f"Pan, lighting, rotation, zoom and reset passed in {len(CATALOG)} viewers.")


def check_board_picking(browser):
    """Shift-dragging a ball pans the board. A tap at its new position rolls it."""
    page = browser.new_page(viewport={"width": 1180, "height": 755})
    for folder in ("Juggleboard", "Tracks"):
        page.goto((PROJECTS / folder / "Review.html").as_uri())
        page.evaluate("""() => {
            const render = viewer.renderer.render.bind(viewer.renderer);
            viewer.renderer.render = (scene, camera) => {
                render(scene, camera);
                const ball = scene.children.find(o => o.userData.role === "ball");
                const r = viewer.renderer.domElement.getBoundingClientRect();
                const p = ball.position.clone().project(camera);
                window.ballPosition = {
                    x:r.left + (1+p.x)*r.width/2, y:r.top + (1-p.y)*r.height/2,
                    along:ball.position.x
                };
            };
        }""")
        for mode in (("single", "trio", "five") if folder == "Tracks" else ("compact",)):
            if folder == "Tracks":
                page.select_option("#mode", mode)
            page.locator("#reset").click()
            ball = page.evaluate("window.ballPosition")
            assert abs(ball["along"]) == 400, mode
            page.mouse.move(ball["x"], ball["y"])
            page.keyboard.down("Shift")
            page.mouse.down()
            page.mouse.move(ball["x"] + 50, ball["y"] - 20, steps=3)
            page.mouse.up()
            page.keyboard.up("Shift")
            moved = page.evaluate("window.ballPosition")
            assert abs(moved["x"] - ball["x"] - 50) < .5, mode
            assert abs(moved["y"] - ball["y"] + 20) < .5, mode
            assert moved["along"] == ball["along"], mode
            page.mouse.click(moved["x"], moved["y"])
            page.wait_for_function("x => window.ballPosition.along === -x", arg=ball["along"], timeout=8000)
    page.close()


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
    for project in CATALOG:
        folder = project["folder"]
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
        assert not page.locator("main :is(button,input,select,canvas):visible").count(), folder
        assert page.locator('aside a[href="Notes.html"]').is_visible(), folder
        for link in page.locator("aside a").all():
            assert (PROJECTS / folder / link.get_attribute("href")).is_file(), folder
    page.close()
    assert not errors, errors


def check_originals(browser):
    """Exercise the controls actually offered by each drawing viewer."""
    page = browser.new_page(viewport={"width": 1040, "height": 720})
    errors = []
    page.on("pageerror", lambda error: errors.append((page.url, str(error))))
    for folder in ORIGINALS:
        page.goto((PROJECTS / folder / "Review.html").as_uri())
        page.wait_for_function("viewer.renderer && viewer.renderer.info.render.calls > 0", timeout=8000)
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
                    frame: viewer.renderer.info.render.frame,
                    heights: viewer.project.pairs.map(pair => pair.positive.mesh.position.z)
                })""")
                page.locator("#play").click()
                # Three.js resets the draw call count on every frame.
                page.wait_for_function("""({frame, heights}) =>
                    viewer.project.elapsed > 550 && viewer.renderer.info.render.frame > frame + 1 &&
                    viewer.project.pairs.every((pair, i) => Math.abs(pair.positive.mesh.position.z - heights[i]) > 1)
                """, arg=before, timeout=8000)
                assert page.evaluate("""studio =>
                    viewer.display.camera === viewer.camera && viewer.renderer.shadowMap.enabled === studio &&
                    viewer.renderer.info.render.calls > 0 && viewer.project.pairs.length === 10 && viewer.project.pairs.every(pair =>
                        Math.abs(pair.positive.mesh.position.z + pair.negative.mesh.position.z - 848) < 1e-6)
                """, mode == "studio")
                page.locator("#play").click()
            for panel in ("1", "2", "3"):
                page.select_option("#assembly", panel)
                assert page.locator("#play").is_disabled()
                assert page.evaluate("""panel => {
                    const shown = viewer.project.items.filter(item => item.mesh.visible);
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
        assert page.evaluate("viewer.renderer && viewer.renderer.info.render.calls > 0"), folder
        page.locator("#path").evaluate("""slider => {
            slider.value = slider.max;
            slider.dispatchEvent(new Event('input'));
        }""")
        assert page.locator("#path").input_value() == "10000", folder
        page.select_option("#count", "1")
        page.locator(f'[data-mode="{mode}"]').click()
        # A visible moving part carries its group in the same order as the assembly.
        groups = page.evaluate("""() => {
            const objects = viewer.scene.children.find(obj => obj.isGroup).children;
            return [...new Set(viewer.data.parts.map((part, i) => objects[i].visible && part[3])
                .filter(name => /^(ball|carrier|counter)/.test(name)))];
        }""")
        assert len(groups) == 1 and groups[0].endswith("0"), (folder, groups)
        if folder in ("Crossweave", "Twin-Tides"):
            visible = """() => {
                const objects = viewer.scene.children.find(obj => obj.isGroup).children;
                return viewer.data.parts.filter((_, i) => objects[i].visible).map(part => part[0]);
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
    page.wait_for_function("viewer.renderer.info.render.calls > 0")
    # Restore a real context and count renders after Three.js has resumed.
    page.evaluate("""() => {
        const canvas = viewer.renderer.domElement;
        const ext = viewer.renderer.getContext().getExtension("WEBGL_lose_context");
        const render = viewer.renderer.render.bind(viewer.renderer);
        let lost = false;
        viewer.renderer.render = (...args) => {
            render(...args);
            if (lost && !viewer.renderer.getContext().isContextLost())
                window.drawn = viewer.renderer.info.render.calls > 0;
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
        check_static(browser)
        check_navigation(browser)
        check_board_picking(browser)
        check_previews(browser)
        check_originals(browser)
        check_automata(browser)
        check_restore(browser)
        browser.close()
        print("Static previews, original drawings, automata controls and WebGL recovery passed.")
