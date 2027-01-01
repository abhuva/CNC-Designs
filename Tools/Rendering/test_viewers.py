"""Edge/Playwright checks for shared navigation, project controls and WebGL recovery."""
import json
from math import dist, isclose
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

TRACKS = ("Magnets-Tracks", "Tracks", "Tracks/v1.0")
BOARDS = ("Magnets-Juggleboard", "Juggleboard", "Juggleboard/v1.0", *TRACKS)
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


def check_domino(browser):
    """Domino and its base open separately and can be assembled in either viewer."""
    page = browser.new_page(viewport={"width": 1180, "height": 755})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto((PROJECTS / "Domino-Board/Hinge.html").as_uri() + "#turning")
    table = page.locator("#sizes tr")
    assert table.count() == 5
    assert table.first.locator("td").all_text_contents() == ["39 / 40","10.1","6.27","41.8","1.31"]
    assert table.nth(2).locator("td").all_text_contents() == ["31 / 32","6.1","4.66","31.0","1.54"]
    page.locator("#friction").press("End")
    assert table.first.locator("td").nth(2).inner_text() == "12.54"
    assert page.locator("#lift").text_content() == "Bare axle +2.22 mm"
    page.locator("#lean").press("Home")
    assert page.locator("#lift").text_content() == "Bare axle 0.00 mm"
    page.goto((PROJECTS / "Magnets-Base/Review.html").as_uri())

    def positions(layer):
        return page.evaluate("""layer => {
            const out = [];
            viewer.scene.traverseVisible(o => {
                if (o.userData.layer === layer) out.push(o.matrix.elements.slice(12, 15));
            });
            return out;
        }""", layer)

    assert page.locator("#join").input_value() == "base"
    assert positions("Cover")==[[0,60,24]] and not positions("Top")
    assert page.locator("#wave").is_hidden()
    page.select_option("#join", "alone")
    assert len(positions("Card"))==10 and len(positions("Magnet"))==10
    page.goto((PROJECTS / "Domino-Board/Review.html").as_uri())
    assert page.locator("#join").input_value() == "solo"
    assert positions("Top")==[[0,60,0]] and not positions("Magnet")
    assert len(positions("Grip"))==8
    page.select_option("#join", "alone")
    assert len(positions("MountRail"))==2 and len(positions("Cheek"))==2
    assert not positions("MountCap") and not positions("Key")
    assert page.locator('#join option[value="keys"],[data-part="Key"]').count()==0
    assert page.locator(".edition summary").inner_text()=="Draft R06"
    assert len(positions("Clip"))==4 and len(positions("Grip"))==8
    assert sorted(positions("Grip"))==[[x,y,22.25] for x in (40,408,648,920) for y in (-46,46)]
    assert not positions("Pin")
    page.select_option("#join","solo")
    assert positions("Top")==[[0,60,0]] and not positions("Magnet")
    assert len(positions("Card"))==10 and not positions("Middle") and not positions("Cover")
    page.select_option("#join","base")
    assert not positions("Top") and not positions("Card")
    assert len(positions("Backer"))==len(positions("Magnet"))==10
    assert positions("Cover")==[[0,60,24]]
    page.locator("#show").click()
    page.locator('[data-part="Cover"]').uncheck()
    assert not positions("Cover") and positions("Middle")==[[0,60,12]]
    assert len(positions("Magnet"))==10
    page.locator('[data-part="Cover"]').check()
    page.keyboard.press("Escape")
    assert page.locator("#wave").is_hidden()
    page.locator("#render").click()
    page.locator("#coat").wait_for()
    page.locator(".pages a", has_text="Inspect").click()
    page.select_option("#join","dock")
    page.locator("#show").click()
    page.locator('[data-part="Magnet"]').uncheck()
    page.keyboard.press("Escape")
    assert not positions("Magnet")
    page.go_back()
    page.locator("#coat").wait_for()
    assert positions("Top")==[[0,60,25]] and len(positions("Magnet"))==10
    assert page.locator("#play").is_hidden()
    page.go_forward()
    page.locator("#join").wait_for()
    assert not positions("Magnet")
    page.locator("#show").click()
    page.locator('[data-part="Magnet"]').check()
    page.keyboard.press("Escape")
    assert positions("Top")==[[14,60,79]] and positions("Ball")==[[480,0,23.75]]
    page.locator("#pos").evaluate("e=>{e.value=500;e.dispatchEvent(new Event('input'))}")
    assert positions("Top")==[[14,60,25]] and positions("Ball")==[[480,0,20]]
    assert sorted(positions("Grip"))==[[x,y,22.25] for x in (54,422,662,934) for y in (-46,46)]
    page.locator("#pos").press("End")
    assert positions("Top")==[[0,60,25]] and positions("Ball")==[[480,0,23.75]]
    for detail in ("hook","catch"):
        page.select_option("#join",detail)
        assert page.locator(f"#{detail}-section").is_visible()
        assert not positions("Card")
        page.locator("#play").click()
        page.wait_for_function("document.getElementById('pos').valueAsNumber>0")
        page.locator("#pos").press("End")
    for layout,x in (("pair",0),("stagger",480)):
        page.select_option("#join",layout)
        assert positions("Middle")==[[0,60,12],[x,180,12]]
        assert len(positions("Card"))==20 and len(positions("Magnet"))==20
    page.select_option("#join","socket")
    page.locator("#gap").press("End")
    assert positions("Middle")==[[0,60,12],[0,180,44]]
    assert positions("Bottom")==[[0,60,0],[0,180,32]]
    assert positions("Top")==[[0,60,25],[0,180,57]]
    page.select_option("#join","stop")
    assert page.input_value("#gap")=="0" and page.get_attribute("#gap","max")=="120"
    assert page.input_value("#pos")=="0"
    assert positions("Cheek")==[[37,0,37],[911,0,37]]
    assert positions("MountRail")==[[960,36,37]]
    page.locator("#show").click()
    page.locator('[data-part="Casing"]').uncheck()
    assert not positions("MountRail") and len(positions("Cheek"))==2
    page.keyboard.press("Escape")
    page.locator("#reset").click()
    page.locator("#play").click()
    page.wait_for_function("document.getElementById('pos').valueAsNumber>0")
    page.locator("#render").click()
    page.locator("#coat").wait_for()
    assert len(positions("Card"))==10 and len(positions("MountRail"))==2
    page.locator(".edition summary").click()
    page.locator('.edition a[href="R05/Review.html"]').click()
    page.wait_for_url((PROJECTS / "Domino-Board/R05/Review.html").as_uri())
    assert page.input_value("#gap") == "0"
    assert len(positions("MountCap")) == 2 and len(positions("MountRail")) == 2
    assert len(positions("Card")) == 10 and len(positions("Disc")) == 20
    assert not positions("Ring") and len(positions("Magnet")) == 10
    assert positions("Key") == [[21,0,12.3],[939,0,12.3]]
    for gap in (0, 120):
        page.locator("#gap").press("End" if gap else "Home")
        page.locator("#pos").press("Home")
        start = positions("Card")
        page.locator("#pos").press("End")
        assert all(a != b for a, b in zip(start, positions("Card")))
        # With the wave leaning right, each leading tip meets the next
        # card's back face. Check the actual viewer transforms and stock.
        assert page.evaluate("""() => {
            const cards=viewer.scene.getObjectsByProperty("isMesh",true)
                .filter(o=>o.userData.layer==="Card");
            return cards.every((card,i)=>{
                card.geometry.computeBoundingBox();
                const box=card.geometry.boundingBox;
                if(box.min.z!==0 || box.max.z!==12)return false;
                if(i===cards.length-1)return true;
                const end=card.localToWorld(new THREE.Vector3(0,box.max.y,box.max.z));
                const contact=cards[i+1].worldToLocal(end);
                return Math.abs(contact.z)<.001 && contact.y>0 && contact.y<box.max.y;
            });
        }""")
        x = 42 if gap else 21
        assert positions("Key") == [[x,0,12.3],[960-x,0,12.3]]
        bars = positions("Backer")
        assert len(bars)==10
        assert all(isclose(dist(a,b),6.7) and isclose(a[2],18+.48*gap)
                   for a,b in zip(bars,positions("Magnet")))
        assert all(isclose(z, 66+gap) for x, y, z in positions("Disc"))
        assert all(isclose(z, 36+gap) for x, y, z in positions("MountRail"))
    play, show = page.locator("#play"), page.locator("#show")
    panel = page.locator("#layer-panel")
    play.click()
    page.wait_for_function("document.getElementById('pos').valueAsNumber < 1000")
    show.click()
    assert panel.get_by_role("switch").count() == 9
    for part in ("Card", "Casing", "Key", "Top", "Middle", "Bottom", "Magnet", "Pin", "Foot"):
        assert positions("MountRail" if part == "Casing" else part)
        panel.locator(f'[data-part="{part}"]').uncheck()
        assert not positions("MountRail" if part == "Casing" else part)
    assert not positions("Backer")
    assert not positions("Disc") and not positions("MountCap") and not positions("MountStop")
    assert play.is_hidden() and page.locator("#wave").is_hidden()
    page.keyboard.press("Escape")
    assert panel.is_hidden()
    page.evaluate("window.originalCamera = viewer.camera")
    page.locator("#render").click()
    page.locator("#coat").wait_for()
    assert show.is_hidden() and page.locator("#gap").is_hidden() and page.locator("#join").is_hidden()
    assert play.is_visible() and play.get_attribute("aria-label") == "Play wave"
    assert len(positions("Card")) == 10 and len(positions("Key")) == 2
    assert len(positions("Foot")) == 8 and all(isclose(z, 66) for _, _, z in positions("Disc"))
    page.select_option("#coat", "green")
    page.select_option("#cards", "yellow")
    page.wait_for_function("""viewer.scene.getObjectsByProperty("isMesh",true)
        .some(o => o.material.map?.image?.complete)""")
    assert page.evaluate("""() => {
        const parts = viewer.scene.getObjectsByProperty('isMesh',true);
        const colour = key => parts.find(o => o.userData.layer === key).material.color.getHexString();
        return originalCamera === viewer.camera && colour('Card') === 'f3df9e' &&
            colour('MountRail') === 'b2cdb5' && colour('Bottom') === 'b2cdb5';
    }""")
    for mode in ("flat", "studio"):
        set_lighting(page, mode)
    page.locator(".pages a", has_text="Inspect").click()
    show.wait_for()
    assert page.input_value("#gap") == "120" and not positions("Top") and play.is_hidden()
    page.locator("#reset").click()
    assert page.input_value("#gap") == "0" and len(positions("Top")) == 1
    assert play.is_visible() and not panel.locator("input:not(:checked)").count()
    # Project a visible point on the moving row. A pan must not trigger the tap.
    def card_point():
        return page.evaluate("""() => {
            const card = viewer.scene.getObjectsByProperty('isMesh',true)
                .filter(o => o.userData.playable)[4];
            const p = card.localToWorld(new THREE.Vector3(0,100,3)).project(viewer.camera);
            const r = viewer.canvas.getBoundingClientRect();
            return [r.left+(1+p.x)*r.width/2, r.top+(1-p.y)*r.height/2];
        }""")
    x, y = card_point()
    page.mouse.move(x, y)
    page.keyboard.down("Shift")
    page.mouse.down()
    page.mouse.move(x+22, y+14)
    page.mouse.up()
    page.keyboard.up("Shift")
    assert play.get_attribute("aria-label") == "Play wave"
    page.mouse.click(*card_point())
    assert play.get_attribute("aria-label") == "Stop wave"
    page.locator("#render").click()
    page.locator("#coat").wait_for()
    assert play.get_attribute("aria-label") == "Stop wave"
    play.click()
    page.locator(".pages a", has_text="Inspect").click()
    show.wait_for()
    page.select_option("#join", "five")
    assert len(positions("Card")) == 50 and len(positions("Magnet")) == 50
    assert len(positions("Key")) == 10 and not positions("Ring")
    for layout, pairs in (("side", 4), ("offset", 2), ("end", 1)):
        page.select_option("#join", layout)
        blocks = positions("Magnet")
        assert len(blocks) == 20 and len(positions("Card")) == 10
        assert sum(isclose(dist(a, b), 16.4) for a in blocks[:10] for b in blocks[10:]) == pairs
    show.click()
    for part in ("Pin", "Top", "Magnet", "Foot"):
        panel.locator(f'[data-part="{part}"]').uncheck()
        assert not positions(part)
    page.locator("#render").click()
    page.locator("#coat").wait_for()
    assert len(positions("Pin")) == 8 and len(positions("Top")) == 2
    assert len(positions("Magnet")) == 20 and len(positions("Foot")) == 16
    assert len(positions("Backer")) == 20
    page.goto((PROJECTS / "Domino-Board/R05/Review.html").as_uri() + "#caps")
    page.wait_for_function("document.getElementById('join').value === 'caps'")
    assert positions("MountCap") == [[0,-72,76],[0,84,76]]
    assert play.get_attribute("aria-label") == "Play assembly"
    play.click()
    page.wait_for_function("document.getElementById('pos').valueAsNumber > 0")
    for value, gap in [(500,18),(1000,0)]:
        page.locator("#pos").evaluate("""(el,value) => {
            el.value = value;
            el.dispatchEvent(new Event('input'));
        }""", value)
        assert positions("MountCap") == [[0,-36-gap,76],[0,48+gap,76]]
        assert positions("MountRail") == [[0,-36,76],[0,48,76]]
        assert positions("MountStop") == [[-5,0,82],[953,0,82]]
    page.goto((PROJECTS / "Domino-Board/R05/Review.html").as_uri() + "#lock")
    page.wait_for_function("document.getElementById('join').value === 'lock'")
    assert play.get_attribute("aria-label") == "Play assembly"
    assert page.locator("#gap").is_hidden()
    assert positions("MountStop") == [[-5,0,82],[953,0,82]]
    play.click()
    page.wait_for_function("document.getElementById('pos').valueAsNumber > 0")
    for value, rail, end in [(400,76,82), (650,76,76), (1000,36,36)]:
        page.locator("#pos").evaluate("""(el,value) => {
            el.value = value;
            el.dispatchEvent(new Event('input'));
        }""", value)
        assert positions("MountStop") == [[25,0,end],[923,0,end]]
        assert all(isclose(z, rail) for _,_,z in positions("MountRail"))
        assert positions("Key") == [[42,0,12.3],[918,0,12.3]]
    previous_feet = positions("Foot")
    page.goto((PROJECTS / "Domino-Board/R05/Review.html").as_uri() + "#keys")
    page.wait_for_function("document.getElementById('join').value === 'keys'")
    assert positions("Key") == [[42,0,12.3],[918,0,12.3]]
    assert not positions("Bottom") and not positions("Foot")
    assert play.get_attribute("aria-label") == "Play assembly"
    play.click()
    page.wait_for_function("document.getElementById('pos').valueAsNumber > 0")
    for value, x in [(0,42), (500,31.5), (1000,21)]:
        page.locator("#pos").evaluate("""(el,value) => {
            el.value = value;
            el.dispatchEvent(new Event('input'));
        }""", value)
        assert positions("Key") == [[x,0,12.3],[960-x,0,12.3]]
        assert len(positions("MountRail")) == 2 and not positions("Ring")
    show.click()
    panel.locator('[data-part="Bottom"]').check()
    assert len(positions("Bottom")) == 1
    panel.locator('[data-part="Bottom"]').uncheck()
    page.select_option("#join", "alone")
    assert len(positions("Bottom")) == 1 and positions("Foot") == previous_feet
    assert page.locator("#gap").is_visible() and page.input_value("#pos") == "500"
    page.goto((PROJECTS / "Domino-Board/R05/Review.html").as_uri() + "#frame")
    page.locator("#cut").wait_for()
    assert page.input_value("#join") == "board" and show.is_hidden()
    for layout in ("trial", "joint", "bottom", "detail", "apart", "alone"):
        page.select_option("#join", layout)
        assert play.is_visible() == (layout in ("trial", "apart", "alone"))
    assert show.is_visible() and len(positions("Card")) == 10
    assert not errors, errors
    page.close()


def check_board_picking(browser):
    """Shift-dragging a ball pans the board. A tap at its new position rolls it."""
    page = browser.new_page(viewport={"width": 1180, "height": 755})
    for folder, fragment in [*((name, "") for name in BOARDS), *((name, "#render") for name in BOARDS if not name.endswith("v1.0"))]:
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
            modes = ("single",)
        if folder == "Magnets-Tracks":
            modes += ("staggered",)
        for mode in modes:
            if folder in TRACKS and folder != "Tracks":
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
            if not folder.endswith("v1.0"):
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
        magnetic = folder.startswith("Magnets-")
        if magnetic:
            magnets = "viewer.scene.children.filter(c => c.userData.role === 'magnet').map(c => c.position.z)"
            track = folder in TRACKS
            magnet_count = 20 if track else 28
            positions = page.evaluate("""viewer.scene.children
                .filter(c => c.userData.role === 'magnet')
                .map(c => [c.position.x, c.position.y,
                           Math.round(Math.sin(c.rotation.z))])""")
            stations = (-360, -120, 120, 360)
            ends = (0,) if track else (-200, 0, 200)
            expected = []
            for depth in (8.2, 14.9):  # Magnet and steel backer
                side = (60 if track else 300) - depth
                expected.extend([x, y, 0] for x in stations for y in (-side, side))
                expected.extend([x, y, 1] for x in (depth-480, 480-depth) for y in ends)
            assert sorted(positions) == sorted(expected)
            assert page.locator("#amount").is_visible()
            page.locator("#amount").press("End")
            assert page.evaluate(magnets) == [198] * magnet_count
            page.locator("#reset").click()
            assert page.evaluate(magnets) == [18] * magnet_count
        show, panel = page.locator("#show"), page.locator("#layer-panel")
        assert panel.is_hidden() and not page.locator("aside [data-part]").count()
        show.click()
        assert panel.is_visible() and show.get_attribute("aria-expanded") == "true"
        assert panel.get_by_role("switch").count() == (6 if magnetic else 5) and page.locator("#play").is_visible()
        assert panel.bounding_box()["y"] > show.bounding_box()["y"] + show.bounding_box()["height"]
        for role in (("magnet", "dowel", "ball") if magnetic else ("dowel", "ball")):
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
        modes = {"single":8, "trio":24, "five":40, "staggered":32} if folder == "Magnets-Tracks" else ({"single":8} if folder == "Tracks" else {"compact":10})
        for mode, count in modes.items():
            if folder == "Magnets-Tracks":
                choose_track_layout(page, mode, render=True)
            n = count//8 if folder in TRACKS else 5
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
    for folder, mode, width in (("Magnets-Juggleboard", "compact", 600), ("Magnets-Tracks", "single", 120)):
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
                       if role == "magnet" and pose[1][3] == side * (width / 2 - 8.2)]
            assert sorted((m[0][3], m[2][3], m[1][1]) for m in magnets) == [
                (x, 18, 1) for x in (-360, -120, 120, 360)]
        assert sorted(p[2][1][3] for p in parts if p[4] == "ball") == list(range(60-width//2, width//2, 120))

    page = browser.new_page(viewport={"width": 375, "height": 812})
    for folder, initial in (("Magnets-Juggleboard", 6), ("Magnets-Tracks", 8)):
        page.goto((PROJECTS / folder / "Notes.html").as_uri() + "#lanes")
        gallery = page.locator("#lanes")
        gallery.locator('img[src="Curved/Long-edge.svg"]').evaluate("img => img.decode()")
        image = gallery.locator('[id^="lanes-"] img:visible')
        assert image.get_attribute("src") == f"Lanes-{initial}.webp"
        for count in (1, 3, 6, 8):
            button = gallery.locator(f'[aria-controls="lanes-{count}"]')
            button.press("Enter")
            assert button.get_attribute("aria-pressed") == "true"
            assert gallery.locator('[aria-pressed="true"]').count() == 1
            assert image.get_attribute("src") == f"Lanes-{count}.webp"
            image.evaluate("img => img.decode()")
            assert gallery.locator("figcaption[aria-live]").inner_text() == image.get_attribute("alt")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
        # A standalone ZIP can also be served over HTTP with no sibling project.
        preview = f"http://standalone.test/{folder}/Notes.html"
        page.route(preview, lambda route: route.fulfill(path=PROJECTS / folder / "Notes.html"), times=1)
        page.goto(preview)
        other = "Magnets-Tracks" if folder == "Magnets-Juggleboard" else "Magnets-Juggleboard"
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
        page.goto((PROJECTS / folder.removeprefix("Magnets-") / "v1.0/Notes.html").as_uri())
        assert not gallery.count() and not page.locator("#contact").count()
    page.close()


def check_related(browser):
    """Switch between family members offline without changing the open tab."""
    page = browser.new_page(viewport={"width": 375, "height": 812})
    domino=PROJECTS / "Domino-Board"
    for name in ("Review.html", "Notes.html"):
        page.goto((domino/name).as_uri())
        for subdir in ("R05","Originals",""):
            if page.locator(".edition").count():
                page.locator(".edition summary").click()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
            page.locator('.related a').filter(has_text={"R05":"Removable","Originals":"Early","":"Standalone lane"}[subdir]).click()
            page.wait_for_url((domino/subdir/name).as_uri())
    for folder, child, label in (("Juggleboard", "v1.0", "Versions"),
                                 ("Tracks", "v1.0", "Versions"),
                                 ("Marble-Plate", "Three-Track", "Variants")):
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
                        if track and historic:
                            assert page.locator("#mode").input_value() == "trio"
                            page.select_option("#mode", "single")
                        assert page.evaluate("""viewer.scene.children.filter(
                            c => c.userData.role === 'wood').length""") == (2 if historic else 3)
                        magnets = """viewer.scene.children.filter(c => c.userData.role === 'magnet')
                                     .map(c => c.position.z)"""
                        assert page.evaluate(magnets) == []
                        assert not page.locator('[data-part="magnet"]').count()
                    else:
                        assert page.locator('a[download][href$=".dxf"]').count() == (3 if historic else 5 if track else 4)
                        assert page.locator('a[download][href^="Plain/Underside-"]').count() == (0 if historic else 2 if track else 1)
                        assert page.locator('a[download][href="Plain/Plain-Lower.dxf"]').count() == int(not historic)
                        assert not page.locator('#lanes').count()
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
            if folder in TRACKS and folder != "Tracks":
                layouts = {"single": 1, "five": 5, "trio": 3}
                if folder == "Magnets-Tracks":
                    layouts["staggered"] = 4
                for view, count in layouts.items():
                    play.click()
                    page.select_option("#mode", view)
                    assert play.get_attribute("aria-label") == "Play pattern"
                    if folder == "Magnets-Tracks":
                        assert page.evaluate("""() => {
                            const parts = viewer.scene.children.filter(c => c.userData.role);
                            return ['wood','magnet','ball','dowel'].map(role =>
                                parts.filter(c => c.userData.role === role).length);
                        }""") == [3*count, 20*count, count, 4*count]
                        if view == "staggered":
                            rows = page.evaluate("""() => [-8.2, 8.2].map(y => viewer.scene.children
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



def check_cord_lanes(browser):
    """Switch the central lane, check its height and run each type of pass."""
    page = browser.new_page(reduced_motion="reduce")
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    def visible(name):
        return page.evaluate("name=>viewer.scene.children.filter(c=>c.visible&&c.name===name).length", name)

    for folder, default in (("Cord-Pendulum","pendulum"), ("Cord-Curved-Tracks","curve"), ("Cord-Tracks","three"), ("Cord-Domino","domino")):
        page.goto((PROJECTS / folder / "Review.html").as_uri())
        assert page.locator("#look").input_value() == default
        if default=="pendulum":
            assert visible("P_Frame")==visible("P_Strip")==visible("P_Pin")==2
            assert visible("P_Stem")==1 and visible("P_Axle")==visible("P_Sleeve")==0
            assert visible("P_Bob")==1 and visible("T_Top")==visible("C_Top")==0
            bob="viewer.scene.children.find(c=>c.name==='P_Bob').matrix.elements"
            assert abs(page.evaluate(bob+"[12]")+322.26)<.1
            page.locator("#angle").fill("30")
            assert "380 mm" in page.inner_text("#swingEstimate")
            assert isclose(page.evaluate(bob+"[12]"),-190)
            # Project the real grip into the current camera and tap it twice.
            for sign in (1,-1):
                x,y=page.evaluate("""() => {
                    const ball=viewer.scene.children.find(c=>c.name==='P_Bob');
                    const p=ball.position.clone().setFromMatrixPosition(ball.matrix).project(viewer.camera);
                    const r=viewer.canvas.getBoundingClientRect();
                    return [r.left+(1+p.x)*r.width/2,r.top+(1-p.y)*r.height/2];
                }""")
                page.mouse.click(x,y)
                page.wait_for_function(f"Math.abs({bob}[12]-({190*sign}))<.001")
                assert isclose(page.evaluate(bob+"[14]"),464-380*(3**.5)/2)
        page.select_option("#look","wrap")
        assert page.evaluate("""() => {
            const counts={};
            viewer.scene.traverseVisible(o=>counts[o.name]=(counts[o.name]||0)+1);
            return counts.Cord===2 && ['Cord wrap','Walnut stick','Braided wrap','Brush tassel']
                .every(k=>counts[k]===4);
        }""")
        assert page.locator("#play").is_hidden()
        page.select_option("#look","cord")
        assert visible("Tube")==4 and page.inner_text("#tubeHeight")=="20.8 mm"
        assert page.evaluate("""viewer.orbit.pitch>0 && viewer.scene.children
            .filter(o=>o.visible&&o.name==='Tube').every(o=>Math.abs(o.matrix.elements[14]-20.8)<.001)""")
        assert not page.locator('[data-part="deck"]').is_checked()
        assert page.locator('[data-part="base"]').is_checked()
        page.locator("#gap").fill("67")
        page.locator("#show").click()
        page.locator('[data-part="base"]').uncheck()
        page.keyboard.press("Escape")
        page.locator("#render").click()
        page.locator("#coat").wait_for()
        assert page.input_value("#look") in ("mixed","pendulumSet")
        assert visible("T_Bottom") and page.inner_text("#mm")=="0 mm"
        page.locator(".pages a", has_text="Inspect").click()
        page.locator("#gap").wait_for()
        assert page.input_value("#look")=="cord" and page.inner_text("#mm")=="67 mm"
        assert not page.locator('[data-part="base"]').is_checked()
        page.select_option("#look","pendulumSet")
        assert visible("P_Bob")==1 and visible("T_Bottom")==2 and visible("Tube")==6
        page.select_option("#look","rest")
        assert visible("C_Rail")==2 and visible("C_Stop")==2
        assert page.locator("#play").is_hidden()
        page.locator("#show").click()
        balls = page.locator('[data-part="balls"]')
        assert not balls.is_checked()
        balls.check()
        page.keyboard.press("Escape")
        x,y,z = page.evaluate("""viewer.scene.children.find(
            o=>o.visible&&o.userData.role==='ball').position.toArray()""")
        assert x == -382 and y == 0 and abs(z-128.9337)<.001
        page.select_option("#look","low")
        for mode in ("Inspect","Render"):
            page.locator(".pages a", has_text=mode).click()
            page.wait_for_function("mode=>document.querySelector('.pages [aria-current=page]').innerText===mode",arg=mode)
            straight, curved = page.evaluate("""viewer.scene.children.filter(
                o=>o.visible&&o.userData.role==='ball').map(o=>o.position.toArray())""")
            assert abs(curved[0]) < 1e-6 and abs(straight[0]) == 400
            assert isclose(curved[2]-straight[2],24) and isclose(curved[2],67.3649167)
        page.select_option("#look","mixed")
        assert visible("C_Rail")==2 and visible("T_Bottom")==1
        assert visible("Tube")==6 and visible("Card")==11
        page.locator("#play").click()
        page.wait_for_function("""viewer.scene.children.some(o=>o.visible&&
            o.userData.role==='ball'&&o.position.z<90&&o.position.z>50)""")
        page.locator("#play").click()
        page.select_option("#look","all")
        assert visible("C_Rail")==0 and visible("T_Bottom")==3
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
        check_domino(browser)
        check_board_picking(browser)
        check_finish(browser)
        check_lane_sets(browser)
        check_cord_lanes(browser)
        check_related(browser)
        check_previews(browser)
        check_originals(browser)
        check_automata(browser)
        check_restore(browser)
        browser.close()
        print("Static previews, original drawings, automata controls and WebGL recovery passed.")
