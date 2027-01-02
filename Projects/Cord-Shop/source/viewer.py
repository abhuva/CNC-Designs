"""Build the draft shop as a portable catalogue project, with no order endpoint."""
from pathlib import Path
import base64
import json
import sys

source = Path(__file__).resolve().parent
folder = source.parent
offline = (source / "viewer.json").exists()
if offline:
    shop = branding = cord = source
    models = (source / "models.js").read_text(encoding="utf8")
else:
    root = folder.parents[1]
    sys.path.insert(0, str(root / "website"))
    from build_shop import models as pack
    models = pack()
    shop = root / "website/shop"
    branding = root / "Branding"
    cord = root / "Tools/Cord"

import viewer_pages as vp


def svg(name):
    return "data:image/svg+xml;base64," + base64.b64encode((branding / name).read_bytes()).decode()


def build():
    meta = vp.metadata(folder)
    title = meta["title"]
    bar = f"""<div class="wrap project-bar">
<a class="viewer-home" href="{vp.SITE}">← Home</a>
<a href="Review.html" aria-current="page">Shop preview</a>
<a href="Notes.html">Design notes</a></div>"""
    routes = ''.join(f'<span id="try-{g["id"]}"></span>' for g in json.loads(vp.read(shop/'games.json')))
    html = vp.fill(vp.read(shop/"index.html"), PROJECT=bar, ROUTES=routes, GAMES=vp.inline_json(vp.read(shop/"games.json")), GUIDE=vp.GUIDE,
                   KEYBOARD=vp.KEYBOARD, LIGHTING=vp.read("lighting.html"), DISPLAY=vp.read("display.html"))
    html = html.replace('<link rel="stylesheet" href="shop.css">', '<style>'+vp.read(shop/"shop.css")+'</style>')
    for name in ("EigenArts.svg", "EigenArts-mark.svg"):
        html = html.replace('"'+name+'"', '"'+svg(name)+'"')
    licence = vp.read("package/LICENSE")
    runtime = "\n".join([f"/* {licence} */",vp.embedded_three(),vp.read("navigation.js"),
                         vp.read("stage.js"),vp.read("plywood.js")])
    scripts = {"models.js":models, "runtime.js":runtime, "wrap.js":vp.read(cord/"wrap.js")}
    for name in ("products.js","model.js","sets.js","de.js","qrcode.js","shop.js"):
        scripts[name] = vp.read(shop/name)
    for name, script in scripts.items():
        html = html.replace(f'<script src="{name}"></script>', f'<script>{script}</script>')
    html = html.replace('<a href="LICENSE">Three.js licence</a>', 'Three.js licence included in the page source.')
    notes = vp.fill(vp.read("shell.html"), TITLE=title, DOCUMENT=title, PAGE="Design notes",
                    STYLE=vp.read("notes.css"), BADGE="<small>Draft</small>", DETAILS="",
                    INSPECT="", RENDER="", NOTES=' aria-current="page"', CONTENT=vp.read(source/"notes.html"))
    notes = notes.replace('href="Review.html">Inspect<', 'href="Review.html">Shop preview<')
    for name, page in (("Review.html",html),("Notes.html",notes)):
        dest = folder/name
        contents = (page+"\n").encode()
        if not dest.exists() or dest.read_bytes()!=contents:
            dest.write_bytes(contents)


if __name__ == "__main__":
    build()
