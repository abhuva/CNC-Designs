"""Exercise the stand-alone shop offline, including navigation, pricing and set editing."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

url=(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[2]/"Projects/Cord-Shop/Review.html").as_uri()
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel="msedge",args=["--enable-unsafe-swiftshader"])
    page=browser.new_page(viewport={"width":1280,"height":920},offline=True)
    page.set_default_timeout(20000)
    errors=[]
    page.on("pageerror",lambda e: errors.append(e.stack or str(e)))
    page.on("requestfailed",lambda r: errors.append(r.url))
    def click(selector):
        page.locator(selector).first.click()
    def choose(key):
        click('[data-val="'+key+'"]')
    def shape_count(name):
        return page.evaluate("""name=>{
            let count=0;viewer.scene.traverseVisible(o=>{if(o.name===name)count++});
            return count;
        }""",name)
    def check_track_edges(rounded, sheets=("Bottom","Middle","Top")):
        # A square sheet has horizontal faces and vertical walls only. Verify
        # the displayed normals too, since averaged normals fake a roundover.
        assert page.evaluate("""([rounded,sheets])=>{
            const T=viewer.T;
            return sheets.every(name=>{
                const g=viewer.scene.getObjectByName(name).geometry;
                const {position,normal}=g.attributes;
                const a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3();
                let slopes=0;
                const count=g.index?.count??position.count;
                for(let i=0;i<count;i+=3){
                    const at=j=>g.index?g.index.getX(i+j):i+j;
                    a.fromBufferAttribute(position,at(0));
                    b.fromBufferAttribute(position,at(1));
                    c.fromBufferAttribute(position,at(2));
                    const n=b.sub(a).cross(c.sub(a)).normalize();
                    if(!n.lengthSq())continue;
                    const z=Math.abs(n.z);
                    if(z>1e-5&&z<.99999){slopes++;continue}
                    for(let j=0;j<3;j++)
                        if(a.fromBufferAttribute(normal,at(j)).dot(n)<.9999)return false;
                }
                return (slopes>0)===(rounded&&name==='Top');
            });
        }""",[rounded,sheets])
    def cords(lanes):
        assert shape_count("Cord")==2 and shape_count("Cord wrap")==4
        assert shape_count("Braided wrap")==shape_count("Walnut stick")==shape_count("Brush tassel")==4
        assert shape_count("Tube")==2*lanes
        assert abs(page.evaluate("viewer.scene.getObjectByName('Cord').scale.y*348+12")-120*lanes)<.001
        assert page.evaluate("""() => {
            const heights=[];
            viewer.scene.traverseVisible(o=>{
                if(['Tube','Cord','Cord wrap'].includes(o.name))heights.push(o.position.z);
            });
            return heights.every(z=>Math.abs(z-20.8)<.001);
        }""")
    def curve_on_deck():
        assert page.evaluate("""() => {
            const bounds=name=>new viewer.T.Box3().setFromObject(viewer.scene.getObjectByName(name));
            const deck=bounds('Middle').max.z;
            const ray=new viewer.T.Raycaster(new viewer.T.Vector3(0,0,-10),new viewer.T.Vector3(0,0,1));
            const base=['Top','Middle','Bottom'].map(k=>viewer.scene.getObjectByName(k));
            return !ray.intersectObjects(base,false).length && Math.abs(deck-24)<.001 && ['Rail','Stop'].every(k=>Math.abs(bounds(k).min.z-deck)<.001)
                && bounds('ball').min.z>deck && models.curve.low>deck+3;
        }""")
    page.goto(url)
    cords(4)
    assert shape_count("ball")==2 and shape_count("Bob")==1 and shape_count("Card")==11
    # A click mid-frame must not send a ball to a negative sample index.
    page.evaluate("""() => {
        const original=window.requestAnimationFrame;
        let callback;
        window.requestAnimationFrame=fn=>{callback=fn;return 0};
        const play=document.getElementById("play");
        play.click();
        callback(performance.now()-100);
        play.click();
        window.requestAnimationFrame=original;
    }""")
    click("#play")
    page.wait_for_function("document.querySelector('#play').getAttribute('aria-pressed')==='true'")
    click("#play")
    click('[data-focus="pair"]')
    cords(3)
    assert shape_count("Card")==11 and shape_count("ball")==2
    click('[data-focus="solo"]')
    cords(1)
    assert shape_count("ball")==1
    click('[data-focus="rhythm"]')
    cords(3)
    assert shape_count("ball")==3
    click('[data-focus="whole"]')
    assert shape_count("Magnet")==20
    # Defaults, optional geometry, both coatings and all three marks.
    for k in ("track","curve","domino","pendulum"):
        click('nav a[href="#'+k+'"]')
        page.wait_for_function("k=>pick?.kind===k",arg=k)
        assert shape_count("Magnet")==shape_count("mark")==0
        cords(1)
        assert page.locator('[data-key="magnet"][aria-pressed="true"]').inner_text().startswith("Cord only")
        if k=="track":check_track_edges(False)
        if k=="curve":curve_on_deck()
        click('[data-focus="wrap"]')
        cords(1)
        assert page.evaluate("viewer.camera.position.distanceTo(new THREE.Vector3(-445.5,-60,20.8))<180")
        click('[data-focus="whole"]')
        amount=page.evaluate("price(pick)")
        choose("paint")
        assert shape_count("mark")==3
        choose("laser")
        click('[data-focus="mark"]')
        choose("engraved")
        assert shape_count("mark")==0
        choose("clear")
        choose("colour")
        choose("Coral")
        page.keyboard.press("Tab")
        page.keyboard.press("Shift+Tab")
        assert page.locator('[data-val="Coral"]:focus-visible').count()==1
        assert page.evaluate("getComputedStyle(document.activeElement).outlineOffset")=="6px"
        click('[data-key="smooth"]')
        choose("true")
        if k=="track":check_track_edges(True)
        if k=="curve":
            curve_on_deck()
            assert page.evaluate("JSON.stringify(models.curve.variants.hardware)===JSON.stringify(models.track.variants.hardware)")
        cords(1)
        assert page.inner_text(".price")=="€"+str(amount+77)
        click('[data-focus="inside"]')
        cords(1)
        assert shape_count("Magnet")==shape_count("Backer")==10 and shape_count("Top")==0
        click('[data-op="add"]')
        page.wait_for_function("document.body.dataset.view==='set'")
        print("Checked",k,flush=True)
    assert shape_count("Top")==4 and shape_count("Magnet")==40
    cords(4)
    click('[data-op="up"]')
    assert page.locator('[data-index="0"] button:focus').count()==1
    click('[data-op="copy"]')
    assert page.locator('[data-index="1"] [data-op="copy"]:focus').count()==1
    assert page.inner_text("#count")=="5"
    click('[data-op="remove"]')
    assert page.locator('[data-index="0"] [data-op="remove"]:focus').count()==1
    click('[data-op="edit"]')
    page.wait_for_function("document.body.dataset.view==='product'")
    choose("none")
    choose("false")
    click('[data-op="add"]')
    page.wait_for_function("document.body.dataset.view==='set'")
    assert shape_count("Magnet")==30
    cords(4)
    page.reload()
    assert page.inner_text("#count")=="4"
    with page.expect_download() as download:
        click('[data-op="download"]')
    summary=download.value.path().read_text(encoding="utf8")
    assert "Example total" in summary and summary.count("Cord only")==1 and summary.count("Cord + magnets")==3
    click('nav a[href="#home"]')
    click('.boardCard')
    page.wait_for_function("page==='board'")
    assert page.inner_text('.price')=='€219' and page.locator('[data-key="support"]').count()==2
    assert shape_count('Foot')==4 and shape_count('ball')==5
    assert '960 × 600 mm' in page.inner_text('#panel')
    assert page.evaluate("""() => {
        const balls=[];
        viewer.scene.traverseVisible(o=>{if(o.name==='ball')balls.push(o.position.y)});
        return balls.sort((a,b)=>a-b).join(',')==='-240,-120,0,120,240';
    }""")
    assert shape_count('Top')==shape_count('Bottom')==1
    assert not page.locator('[data-key="magnet"],[data-focus="wrap"]').count()
    assert page.evaluate("models.board.roll.rollingRadius===24 && models.board.squareRoll.rollingRadius===24")
    assert page.evaluate("""() => {
        const {roll,squareRoll,meshes}=models.board;
        return [roll,squareRoll].every(r=>r.radians.length===r.rise.length &&
            r.radians.length>0 && r.radians.every(Number.isFinite)) &&
            ['Top','optsquare','optcut','optsquareCut','ink0','ink1'].every(k=>meshes[k].every(s=>s.length>0));
    }""")
    check_track_edges(False,("Bottom","Top"))
    click('[data-focus="mark"]')
    choose("paint")
    assert shape_count('mark')==2
    assert page.evaluate("""() => {
        const parts=viewer.scene.getObjectByName('Top').children;
        const box=new THREE.Box3();
        parts.forEach(part=>box.expandByObject(part));
        return box.max.y-box.min.y>175 && new Set(parts.map(p=>p.material.color.getHex())).size===2;
    }""")
    choose("laser")
    assert shape_count('mark')==2
    choose("engraved")
    assert shape_count('mark')==0
    assert page.evaluate("viewer.scene.getObjectByName('Top').geometry.attributes.position.array.some((x,i)=>i%3===2&&x===9)")
    choose("oil")
    choose("clear")
    assert page.inner_text('.price')=='€241'
    choose("spray")
    choose("none")
    click('[data-focus="whole"]')
    click('[data-lighting]')
    assert page.locator('[data-lighting="flat"]').count()==1
    click('[data-lighting]')
    for name in ('Middle','Cord','Tube','Magnet'):
        assert not shape_count(name)
    click('#play')
    page.wait_for_function("Math.abs(viewer.scene.getObjectByName('ball').position.x)<395")
    click('[data-focus="feet"]')
    assert page.evaluate("viewer.orbit.pitch")<0 and not shape_count('ball')
    click('[data-op="add"]')
    page.wait_for_function("page==='set'")
    cords(4)
    assert '480 mm' in page.inner_text('#panel') and 'standalone Juggleboard' in page.inner_text('#panel')
    assert shape_count('ball')==7
    assert '600 mm each' in page.inner_text('#panel')
    page.reload()
    assert page.inner_text("#count")=="5"
    with page.expect_download() as download:
        click('[data-op="download"]')
    text=download.value.path().read_text(encoding="utf8")
    assert 'Five lanes · Two layers · Four rubber feet · Sage spray' in text and '€219' in text
    assert text.count('Cord only')==1 and text.count('Cord + magnets')==3
    for n in range(4):
        click('[data-op="remove"]')
    assert not shape_count('Cord') and page.inner_text('.sum b:last-child')=='€219'
    click('[data-op="copy"]')
    assert shape_count('Foot')==8 and not shape_count('Cord')
    assert shape_count('ball')==10
    assert page.evaluate("""() => {
        const centres=[];
        viewer.scene.traverseVisible(o=>{if(o.name==='Bottom')centres.push(o.parent.position.y)});
        return Math.abs(centres[1]-centres[0])>600;
    }""")
    click('[data-op="edit"]')
    page.wait_for_function("page==='board' && edit===0")
    choose("plywood")
    assert page.inner_text('.price')=='€324' and shape_count('Foot')==0
    assert shape_count('Third layer')==1 and shape_count('ball')==5
    assert page.evaluate("""() => {
        const bounds=name=>new THREE.Box3().setFromObject(viewer.scene.getObjectByName(name),true);
        const sheet=bounds('Third layer'),floor=sheet.min.z;
        const peg=bounds('rod4_36.000');
        return floor===-2.75 && sheet.max.z===bounds('Bottom').min.z &&
            bounds('Top').max.z-floor===36 && peg.min.z===floor && peg.max.z===floor+36 &&
            bounds('ball').min.z-floor>3.36;
    }""")
    choose("colour")
    choose("Sky")
    click('[data-key="smooth"]')
    check_track_edges(True,("Third layer","Bottom","Top"))
    choose("engraved")
    check_track_edges(True,("Third layer","Bottom","Top"))
    assert page.inner_text('.price')=='€371'
    assert not any(shape_count(k) for k in ('Foot','Cord','Tube','Magnet','Backer'))
    click('[data-op="add"]')
    page.wait_for_function("page==='set'")
    page.reload()
    assert page.inner_text('.sum b:last-child')=='€590'
    assert shape_count('Third layer')==1 and shape_count('Foot')==4
    with page.expect_download() as download:
        click('[data-op="download"]')
    text=download.value.path().read_text(encoding="utf8")
    assert 'Three layers · No feet · Sky varnish · Rounded edges · Engraved signature' in text
    assert 'Four rubber feet' in text and '€590' in text
    click('nav a[href="#track"]')
    click('a[href="#workshop"]')
    page.wait_for_function("page==='home'&&location.hash==='#workshop'")
    assert page.locator('#workshop').is_visible()
    page.set_viewport_size({"width":375,"height":810})
    for key in ("home","features","board","pendulum","set"):
        page.goto(url+"#"+key)
        page.wait_for_function("key=>page===key",arg=key)
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
    for _ in range(2):
        click('[data-op="remove"]')
    assert page.locator('#panel a.primary:focus').count()==1
    click('nav a[href="#features"]')
    page.wait_for_function("page==='features'")
    assert shape_count('Bob')==1 and shape_count('ball')==4
    cords(5)
    for name in ('cord','wrap','magnets','feet','plywood','square','round','oil','clear','colour'):
        click('[data-demo="'+name+'"]')
        assert page.locator('[data-demo="'+name+'"][aria-pressed=true]').count()==1
        if name=='magnets':
            assert shape_count('Magnet')==20 and not shape_count('Top')
        if name in ('square','round'):
            check_track_edges(name=='round')
        if name=='plywood':
            assert shape_count('Third layer')==1 and not shape_count('Foot')
    assert page.inner_text("#count")=="0"
    click('[data-demo="return"]')
    assert shape_count('Card')==22 and shape_count('ball')==3
    click('#addRow')
    page.wait_for_function("page==='set'")
    assert page.evaluate('items.map(o=>o.kind)')==['domino','curve','curve','curve','domino']
    cords(5)
    page.evaluate("localStorage.setItem(storage,JSON.stringify([{kind:'board'}]))")
    page.reload()
    assert page.inner_text('.sum b:last-child')=='€219' and shape_count('Foot')==4
    assert not errors,errors
    browser.close()
    print("Standalone board, four modular lanes, saved sets, download and mobile layout passed.")
