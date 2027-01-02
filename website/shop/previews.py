"""Refresh shop thumbnails from the same WebGL assemblies as the interactive preview."""
from pathlib import Path
import base64
import sys
from playwright.sync_api import sync_playwright

folder=Path(__file__).resolve().parent
site=folder.parents[1]/"site/shop"
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel="msedge",args=["--enable-unsafe-swiftshader"])
    page=browser.new_page(viewport={"width":1260,"height":920},offline=True)
    page.goto((site/"index.html").as_uri())
    page.wait_for_function("viewer.renderer.info.render.calls>0")
    page.add_style_tag(content="#stage{width:850px!important;height:650px!important}")
    page.wait_for_function("viewer.canvas.width===850")
    for name in ("set","track","curve","domino","pendulum","joint","board","three","echo","trio","all","stations","duo","swing"):
        if sys.argv[1:] and name not in sys.argv[1:]:
            continue
        url=page.evaluate("""name=>{
            const joint=name==='joint',all=name==='set';
            const groups={duo:[base('track'),base('track')],swing:[base('curve'),base('pendulum')]};
            const items=groups[name]||(['three','echo','trio','all','stations'].includes(name)?pieces(name):joint?[examples[2],examples[1]]:all?examples:name==='board'?[base(name)]:examples.filter(x=>x.kind===name));
            viewer.project.show(items,joint?'inside':'whole');
            if(joint){
                viewer.orbit.yaw=-.48;
                viewer.orbit.pitch=1.02;
                viewer.display.frame(new THREE.Vector3(-368,0,9),[260,213],530);
            }else if(!all&&items.length===1){
                viewer.orbit.yaw=-.86;viewer.orbit.pitch=name==='pendulum'?.34:.53;
                viewer.project.draw();
            }
            return viewer.canvas.toDataURL('image/webp',.94).split(',')[1];
        }""",name)
        (site.parents[1]/"Projects/Cord-Shop"/(name+".webp")).write_bytes(base64.b64decode(url))
    browser.close()
