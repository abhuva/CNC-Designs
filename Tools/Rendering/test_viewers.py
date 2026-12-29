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
from viewer_pages import BUILDER_FILES, SITE


PROJECTS = Path(__file__).resolve().parents[2] / "Projects"
with (PROJECTS.parent / "website/catalog.toml").open("rb") as source:
    CATALOG = tomllib.load(source)["project"]

TRACKS = ("Tracks", "Tracks/v1.0")
BOARDS = ("Juggleboard", "Juggleboard/v1.0", *TRACKS)
ORIGINALS = (*BOARDS, "Newton", "Puzzle", "Domino-Board/Originals")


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


def set_lighting(page, mode):
    button = page.locator("#stage [data-lighting]")
    assert button.count() == 1 and button.inner_text() == ""
    if button.get_attribute("data-lighting") != mode:
        button.click()
    studio = mode == "studio"
    assert button.get_attribute("aria-pressed") == str(studio).lower()
    assert page.evaluate("viewer.renderer.shadowMap.enabled") == studio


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
        set_lighting(page, "flat")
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
        set_lighting(page, "studio")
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


def choose_track_layout(page, mode, render):
    if render:
        page.locator(".pages a", has_text="Inspect").click()
    page.select_option("#mode", mode)
    if render:
        page.locator("#render").click()
        page.locator("#coat").wait_for()


def check_board_picking(browser):
    """Shift-dragging a ball pans the board. A tap at its new position rolls it."""
    page = browser.new_page(viewport={"width": 1180, "height": 755})
    for folder, fragment in [*((name, "") for name in BOARDS), ("Juggleboard", "#render"), ("Tracks", "#render")]:
        page.goto((PROJECTS / folder / "Review.html").as_uri() + fragment)
        page.evaluate("""() => {
            const render = viewer.renderer.render.bind(viewer.renderer);
            viewer.renderer.render = (scene, camera) => {
                render(scene, camera);
                const ball = scene.children.find(o => o.userData.role === "ball");
                const r = viewer.renderer.domElement.getBoundingClientRect();
                const p = ball.position.clone().project(camera);
                window.ballPosition = {
                    x:r.left + (1+p.x)*r.width/2, y:r.top + (1-p.y)*r.height/2,
                    along:ball.position.x, angle:ball.rotation.y
                };
            };
        }""")
        modes = ("single", "trio", "five") if folder in TRACKS else ("compact",)
        if folder == "Tracks":
            modes += ("staggered",)
        for mode in modes:
            if folder in TRACKS:
                choose_track_layout(page, mode, render=fragment == "#render")
            page.locator("#reset").click()
            ball = page.evaluate("window.ballPosition")
            centre = -720 if mode == "staggered" else 0
            assert abs(ball["along"] - centre) == 400, mode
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
            page.wait_for_function("x => window.ballPosition.along === x", arg=2*centre - ball["along"], timeout=8000)
            if folder in ("Juggleboard", "Tracks"):
                rotation = page.evaluate("window.ballPosition.angle") - ball["angle"]
                assert isclose(abs(rotation), 32.47, abs_tol=.01), mode
    page.close()


def check_palette(page):
    """The same matte coat covers the boards, recessed faces and dowels."""
    assert page.locator("aside select:visible").count() == 2
    assert page.locator("#coat option").count() == 5
    assert page.locator("#ball-set option").count() == 4
    assert not page.locator("aside input:visible, aside button:visible").count()
    for shade, colour in (("red", "e7a19a"), ("blue", "aacbe2"), ("yellow", "f3df9e"),
                          ("9001", "fffae6"), ("green", "b2cdb5")):
        page.select_option("#coat", shade)
        assert page.evaluate("""colour => {
            const parts = viewer.scene.children.filter(c => ['wood','dowel'].includes(c.userData.role));
            const timber = parts.find(c => c.userData.role === 'wood').material;
            return parts.filter(c => c.userData.role === 'wood').every(c =>
                c.material === timber && !c.material.vertexColors && !c.geometry.hasAttribute('engraved')) &&
                parts.every(c =>
                c.material.roughness >= .8 && c.material.color.getHexString() === colour);
        }""", colour)
    for i, centre in enumerate(("01b949", "e5e5e5", "f27327", "dede2e")):
        page.select_option("#ball-set", index=i)
        colours = page.evaluate("""viewer.scene.children.filter(o => o.userData.role === 'ball')
            .map(o => o.material.color.getHexString())""")
        assert colours == colours[::-1] and colours[len(colours)//2] == centre
        assert colours.count(centre) == 1
    assert "coat=green&balls=orange-blue-yellow" in page.locator("#companion").get_attribute("href")


def check_finish(browser):
    page = browser.new_page(viewport={"width": 390, "height": 844})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    for folder in BOARDS:
        page.goto((PROJECTS / folder / "Review.html").as_uri())
        assert page.locator(".pages [aria-current=page]").inner_text() == "Inspect"
        assert page.locator("#amount").is_visible()
        if folder.endswith("v1.0"):
            assert not page.locator("#render, #coat").count()
            continue
        show, panel = page.locator("#show"), page.locator("#layer-panel")
        assert panel.is_hidden() and not page.locator("aside [data-part]").count()
        show.click()
        assert panel.is_visible() and show.get_attribute("aria-expanded") == "true"
        assert panel.get_by_role("switch").count() == 6 and page.locator("#play").is_visible()
        assert panel.bounding_box()["y"] > show.bounding_box()["y"] + show.bounding_box()["height"]
        for role in ("magnet", "dowel", "ball"):
            switch = panel.locator(f'[data-part="{role}"]')
            switch.uncheck()
            assert page.evaluate("""role => viewer.scene.children
                .filter(o => o.userData.role === role).every(o => !o.visible)""", role)
        assert page.locator("#play").is_hidden()
        page.keyboard.press("Escape")
        assert panel.is_hidden() and show.evaluate("el => el === document.activeElement")
        show.press("Enter")
        top = panel.locator('[data-part="Top"]')
        top.uncheck()
        top_visible = "viewer.scene.children.filter(c => c.userData.role === 'wood')[2].visible"
        assert not page.evaluate(top_visible)
        page.locator("#amount").press("End")
        page.locator("#canvas").press("ArrowLeft")
        assert panel.is_hidden()
        page.evaluate("window.originalCamera = viewer.camera")
        page.locator("#render").click()
        page.locator("#coat").wait_for()
        assert page.locator(".pages [aria-current=page]").inner_text() == "Render"
        assert page.locator("#amount").is_hidden() and page.locator("#show").is_hidden()
        assert top.is_hidden() and page.evaluate(top_visible)
        assert page.locator("#play").is_visible()
        assert page.evaluate("""originalCamera === viewer.camera &&
            viewer.scene.children.filter(c => c.userData.role === 'ball').every(c => c.visible) &&
            viewer.scene.children.filter(c => c.userData.role === 'magnet').every(c => c.position.z === 18)""")
        check_palette(page)
        page.locator(".pages a", has_text="Inspect").click()
        page.locator("#amount").wait_for()
        assert page.locator("#amount").input_value() == "300"
        assert not top.is_checked() and not page.evaluate(top_visible)
        assert page.locator("#play").is_hidden()
        page.locator("#reset").click()
        assert top.is_checked() and page.evaluate(top_visible)
        page.locator("#render").click()
        page.locator("#coat").wait_for()
        assert page.locator("#coat").input_value() == "green"
        assert page.locator("#ball-set").input_value() == "orange-blue-yellow"
        for lighting in ("flat", "studio"):
            set_lighting(page, lighting)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
        page.wait_for_function("""viewer.scene.children.some(o =>
            o.userData.role === 'wood' && o.material.map?.image?.complete)""")
        modes = {"single":8, "trio":24, "five":40, "staggered":32} if folder == "Tracks" else {"compact":10}
        for mode, count in modes.items():
            if folder == "Tracks":
                choose_track_layout(page, mode, render=True)
            n = count//8 if folder == "Tracks" else 5
            assert page.locator("#strip span").count() == n
            assert page.evaluate("""viewer.scene.children.filter(o => o.userData.role === 'ball')
                .map(o => o.material.color.getHexString())""") == {
                    1: ["dede2e"], 3: ["1c68ba", "dede2e", "1c68ba"],
                    4: ["f27327", "1c68ba", "1c68ba", "f27327"],
                    5: ["f27327", "1c68ba", "dede2e", "1c68ba", "f27327"]}[n]
            assert page.evaluate("""() => {
                const feet = [];
                viewer.scene.traverseVisible(o => {
                    if (o.userData.role === 'foot') feet.push(o);
                });
                for (const foot of feet) {
                    const box = new THREE.Box3().setFromObject(foot);
                    if (Math.abs(box.min.z + 2.75) > .001 || box.max.z !== 2 ||
                        Math.abs(box.max.x - box.min.x - 15.9) > .001) return -1;
                }
                return feet.length;
            }""") == count, mode
        page.locator("#play").click()
        page.locator(".pages a", has_text="Inspect").click()
        page.locator("#amount").wait_for()
        assert page.locator("#amount").is_visible()
        assert page.evaluate("""viewer.scene.getObjectsByProperty('isMesh',true)
            .every(o => o.userData.role !== 'foot' || !o.visible)""")
        page.locator("#render").click()
        page.locator("#coat").wait_for()
        assert page.locator("#play").get_attribute("aria-label") == "Stop pattern"
        page.locator("#play").click()
        assert not errors, errors
    page.close()


def check_lane_sets(browser):
    """Compare the actual V2 assemblies and the layouts in both offline galleries."""
    for folder, mode, width in (("Juggleboard", "compact", 600), ("Tracks", "single", 120)):
        model = json.loads((PROJECTS / folder / "view.json").read_bytes())
        parts = model["models"][mode]
        # The parallel run ends 250 mm from the centre. Check both R6 arcs
        # in the exported mesh, including the tangent points on either face.
        top = model["meshes"]["Top"][0]
        for side in (-1, 1):
            arc = [(side*y, z) for x, y, z in top
                   if abs(x - 250) < .01 and 40 <= side*y <= 46 and z >= 6]
            assert (40, 6) in arc and (46, 12) in arc and len(arc) > 2
            assert all(isclose((y-46)**2 + (z-6)**2, 36, abs_tol=.001) for y, z in arc)
        assert isclose(max(model["roll"]["rise"]), 17.57, abs_tol=.01)
        roll = model["roll"]
        assert isclose(roll["rollingRadius"], 24)
        assert isclose(roll["rise"][0], 4.63508) and roll["rise"][-1] == 0
        assert len(roll["radians"]) == len(roll["rise"])
        assert all(b > a for a, b in zip(roll["radians"], roll["radians"][1:]))
        # All through-cut vertices at the glue joint must coincide. Only
        # the magnet slots add extra vertices to the middle sheet.
        bottom = {(x, y) for x, y, z in model["meshes"]["Bottom"][0] if z == 12}
        middle = {(x, y) for x, y, z in model["meshes"]["Middle"][0] if z == 0}
        assert bottom < middle
        assert all((x, y) in bottom for x in (-250, 250) for y in (-32, 32))
        for side in (-1, 1):
            magnets = [pose for _, _, pose, _, role, _ in parts
                       if role == "magnet" and pose[1][3] == side * (width / 2 - 5.5)]
            assert sorted((m[0][3], m[2][3], m[1][1]) for m in magnets) == [
                (x, 18, 1) for x in (-360, -120, 120, 360)]
        assert sorted(p[2][1][3] for p in parts if p[4] == "ball") == list(range(60-width//2, width//2, 120))

    page = browser.new_page(viewport={"width": 375, "height": 812})
    for folder, initial in (("Juggleboard", 6), ("Tracks", 8)):
        page.goto((PROJECTS / folder / "Notes.html").as_uri() + "#lanes")
        gallery = page.locator("#lanes")
        image = gallery.locator("img:visible")
        assert image.get_attribute("src") == f"Lanes-{initial}.webp"
        for count in (1, 3, 6, 8):
            button = gallery.locator(f'[aria-controls="lanes-{count}"]')
            button.press("Enter")
            assert button.get_attribute("aria-pressed") == "true"
            assert gallery.locator('[aria-pressed="true"]').count() == 1
            assert image.get_attribute("src") == f"Lanes-{count}.webp"
            image.evaluate("img => img.decode()")
            assert gallery.locator("figcaption").inner_text() == image.get_attribute("alt")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
        # A standalone ZIP can also be served over HTTP with no sibling project.
        preview = f"http://standalone.test/{folder}/Notes.html"
        page.route(preview, lambda route: route.fulfill(path=PROJECTS / folder / "Notes.html"), times=1)
        page.goto(preview)
        other = "Tracks" if folder == "Juggleboard" else "Juggleboard"
        assert gallery.locator("[data-companion]").get_attribute("href") == f"{SITE}files/{other}/Notes.html#lanes"
        page.goto((PROJECTS / folder / "Notes.html").as_uri() + "#contact")
        for drawing, opening, gap, clearance in (("Straight", 64, 3.40, 8), ("Pocket", 70, 1.90, 3.36)):
            path = f"Curved/{drawing}.svg"
            diagram = page.locator(f'#contact a[href="{path}"] img[src="{path}"]')
            diagram.evaluate("img => img.decode()")
            svg = (PROJECTS / folder / path).read_text(encoding="utf-8")
            for value in (opening, f"{gap:.2f}", f"{clearance:.2f}"):
                assert f"{value} mm" in svg and f"{value} mm" in diagram.get_attribute("alt")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
        page.goto((PROJECTS / folder / "v1.0/Notes.html").as_uri())
        assert not gallery.count() and not page.locator("#contact").count()
    page.close()


def check_related(browser):
    """Switch between family members offline without changing the open tab."""
    page = browser.new_page(viewport={"width": 375, "height": 812})
    for folder, child, label in (("Juggleboard", "v1.0", "Versions"),
                                 ("Tracks", "v1.0", "Versions"),
                                 ("Marble-Plate", "Three-Track", "Variants"),
                                 ("Domino-Board", "Originals", "Studies")):
        for name in ("Review.html", "Notes.html"):
            current = (PROJECTS / folder / name).as_uri()
            page.goto(current)
            for url in ((PROJECTS / folder / child / name).as_uri(), current):
                group = page.locator(f'.related[aria-label="{label}"]')
                if label == "Versions":
                    badge = page.locator(".edition summary")
                    assert badge.inner_text() == ("Draft V2.0" if page.url == current else "Original V1.0")
                    assert group.is_hidden()
                    badge.press("Enter")
                    assert group.is_visible()
                    page.keyboard.press("Escape")
                    assert group.is_hidden()
                    badge.click()
                    page.locator("h1").click()
                    assert group.is_hidden()
                    badge.click()
                assert group.locator('[aria-current="true"]').is_visible()
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                group.locator("a").click()
                page.wait_for_url(url)
                if label == "Versions":
                    historic = url != current
                    track = folder == "Tracks"
                    if name == "Review.html":
                        if track:
                            assert page.locator("#mode").input_value() == ("trio" if historic else "single")
                            page.select_option("#mode", "single")
                        assert page.evaluate("""viewer.scene.children.filter(
                            c => c.userData.role === 'wood').length""") == (2 if historic else 3)
                        magnets = """viewer.scene.children.filter(c => c.userData.role === 'magnet')
                                     .map(c => c.position.z)"""
                        magnet_count = 10 if track else 14
                        assert page.evaluate(magnets) == ([] if historic else [18] * magnet_count)
                        if not historic:
                            positions = page.evaluate("""viewer.scene.children
                                .filter(c => c.userData.role === 'magnet')
                                .map(c => [c.position.x, c.position.y,
                                           Math.round(Math.sin(c.rotation.z))])""")
                            side = 54.5 if track else 294.5
                            stations = (-360, -120, 120, 360)
                            ends = (0,) if track else (-200, 0, 200)
                            assert sorted(positions) == sorted(
                                [[x, y, 0] for x in stations for y in (-side, side)] +
                                [[x, y, 1] for x in (-474.5, 474.5) for y in ends])
                            assert page.locator("#amount").is_visible()
                            page.locator("#amount").press("End")
                            assert page.evaluate(magnets) == [198] * magnet_count
                            page.locator("#reset").click()
                            assert page.evaluate(magnets) == [18] * magnet_count
                    else:
                        assert page.locator('a[download][href$=".dxf"]').count() == (3 if historic else 7 if track else 5)
                        assert page.locator('a[download][href^="Curved/Underside-"]').count() == (0 if historic else 3 if track else 2)
                        assert page.locator('a[download][href="Curved/Middle.dxf"]').count() == int(not historic)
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
            set_lighting(page, mode)
        if folder in BOARDS:
            assert not page.locator("#top,#side,#persp").count()
            play = page.locator("#stage #play")
            show = page.locator("#stage #show")
            toggle = show if folder.endswith("v1.0") else page.locator('[data-part="ball"]')

            def balls_on():
                return toggle.get_attribute("aria-pressed") == "true" if toggle is show else toggle.is_checked()

            assert balls_on()
            assert play.get_attribute("aria-label") == "Play pattern"
            play.click()
            assert play.get_attribute("aria-label") == "Stop pattern"
            assert play.locator("rect").is_visible() and play.locator("path").is_hidden()
            page.wait_for_function("""viewer.scene.children.some(
                o => o.userData.role === 'ball' && Math.abs(o.position.x) < 400)""")
            play.click()
            assert play.locator("path").is_visible() and play.locator("rect").is_hidden()
            play.click()
            if toggle is not show:
                show.click()
            toggle.click()
            assert not balls_on() and play.is_hidden()
            assert not page.evaluate("viewer.scene.children.some(o => o.userData.role === 'ball' && o.visible)")
            toggle.press("Space")
            assert play.is_visible() and play.get_attribute("aria-label") == "Play pattern"
            assert page.evaluate("viewer.scene.children.every(o => o.userData.role !== 'ball' || o.visible)")
            toggle.click()
            page.locator("#reset").click()
            assert play.is_visible() and balls_on()
            if folder in TRACKS:
                layouts = {"single": 1, "five": 5, "trio": 3}
                if folder == "Tracks":
                    layouts["staggered"] = 4
                for view, count in layouts.items():
                    play.click()
                    page.select_option("#mode", view)
                    assert play.get_attribute("aria-label") == "Play pattern"
                    if folder == "Tracks":
                        assert page.evaluate("""() => {
                            const parts = viewer.scene.children.filter(c => c.userData.role);
                            return ['wood','magnet','ball','dowel'].map(role =>
                                parts.filter(c => c.userData.role === role).length);
                        }""") == [3*count, 10*count, count, 4*count]
                        if view == "staggered":
                            rows = page.evaluate("""() => [-5.5, 5.5].map(y => viewer.scene.children
                                .filter(c => c.userData.role === 'magnet' && c.position.y === y)
                                .map(c => c.position.x).sort((a,b) => a-b))""")
                            assert rows == [list(range(-1080, 601, 240)), list(range(-600, 1081, 240))]
                            assert rows[0][2:] == rows[1][:-2]
                        assert page.evaluate("""() => viewer.scene.children
                            .filter(c => c.userData.role === 'wood')
                            .every(c => c.material.vertexColors === c.geometry.hasAttribute('color'))
                        """), f"Wood material and engraving colours disagree in {view}"
        elif folder == "Newton":
            assert not page.locator("#mode,#top,#side,#persp").count()
            assert page.locator("#assembly option").all_text_contents() == [
                "Whole frame", "Top panel", "Side panel A", "Side panel B"
            ]
            for mode in ("studio", "flat"):
                set_lighting(page, mode)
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
        check_finish(browser)
        check_lane_sets(browser)
        check_related(browser)
        check_previews(browser)
        check_originals(browser)
        check_automata(browser)
        check_restore(browser)
        browser.close()
        print("Static previews, original drawings, automata controls and WebGL recovery passed.")
