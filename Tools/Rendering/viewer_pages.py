"""Build the same pair of self-contained pages in a checkout or an extracted ZIP."""
import base64
from html import escape
import json
import posixpath
from pathlib import Path
import re
import tomllib
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
BUILDER_FILES = (
    "viewer_pages.py", "shell.html", "render.css", "notes.css", "stage.html", "stage.js",
    "lighting.html", "navigation.js", "display.html", "package/build/three.min.js", "package/LICENSE",
    "static.js", "related.css", "edition.html", "playback.html", "playback.css", "playback.js",
)
FINISH_FILES = ("plywood.js", "finish.css", "paint.js", "plywood_diff_1k.jpg")
GUIDE = "Drag to rotate · Shift + drag to pan · Scroll to zoom"
KEYBOARD = "Arrow keys rotate. Shift + arrow keys pan. Plus and minus zoom."
SITE = "https://abhuva.github.io/CNC-Designs/"
RELATIONS = {"version": "Versions", "variant": "Variants", "study": "Studies"}


def family_links(projects, item):
    """Keep family order and labels identical on cards, project pages and viewers."""
    root = item.get("parent", item.get("slug"))
    members = [p for p in projects if p.get("parent", p.get("slug")) == root]
    if len(members) < 2:
        return []
    return [dict(folder=p["folder"], slug=p.get("permalink", p["slug"]),
                 relation=p.get("relation", "main"), label=p["label"], released=p.get("released", False))
            for p in sorted(members, key=lambda p: bool(p.get("parent")))]


def group_label(links):
    kinds = {RELATIONS[p["relation"]] for p in links if p["relation"] != "main"}
    return next(iter(kinds)) if len(kinds) == 1 else "Related designs"


def switcher(item, page):
    links = item.get("related", [])
    if not links:
        return ""
    title = group_label(links)
    parts = [f'<div class="related" role="navigation" aria-label="{title}"><span>{title}</span>']
    for link in links:
        text = escape(link["label"])
        if link["folder"] == item["folder"]:
            parts.append(f'<strong aria-current="true">{text}</strong>')
        else:
            if link.get("online"):
                base = SITE + "files/" + quote(link["folder"])
                text += " ↗"
            else:
                base = quote(posixpath.relpath(link["folder"], item["folder"]))
            parts.append(f'<a href="{base}/{page}">{text}</a>')
    return "".join(parts) + "</div>"


def read(name):
    return (HERE / name).read_text(encoding="utf-8-sig").strip()


def embedded_three():
    # Keep the vendored file intact. Omit only the legacy bundle notice in offline pages.
    # The comma after the notice makes the anonymous function an expression.
    library = read("package/build/three.min.js")
    notice, _, body = library.partition("\n")
    legacy = """console.warn('Scripts "build/three.js" and "build/three.min.js" are deprecated"""
    if notice.startswith(legacy) and notice.endswith("),") and body.startswith("/**"):
        return "void " + body
    return library


def metadata(folder):
    # The website exports just this family's records alongside the builder.
    local = HERE / "viewer.json"
    if local.is_file():
        projects = json.loads(read(local))
        key = folder.relative_to(HERE.parent.parent).as_posix()
    else:
        root = HERE.parents[1]
        projects = tomllib.loads(read(root / "website/catalog.toml"))["project"]
        key = folder.relative_to(root / "Projects").as_posix()
    item = next(item for item in projects if item["folder"] == key)
    if not local.is_file():
        item["related"] = family_links(projects, item)
    return item


def fill(template, **values):
    # Substitute once so project data and third-party scripts are opaque to the template.
    return re.sub(r"__([A-Z_]+)__", lambda m: values[m[1]], template)


def inline_json(text):
    # Preserve the precision and compact encoding supplied by the geometry builder.
    return text.replace("<", "\\u003c")


def downloads(folder):
    links = []
    for path in sorted(folder.glob("*.step")):
        links.append(f'<a download href="{quote(path.name)}">{escape(path.stem)} <span>STEP ↓</span></a>')
    drawings = sorted((folder / "DXF").rglob("*.dxf"))
    if drawings:
        links.append(f'<details><summary>{len(drawings)} DXF drawings</summary>')
        for path in drawings:
            name = path.relative_to(folder).as_posix()
            links.append(f'<a download href="{quote(name)}">{escape(path.stem)} <span>DXF ↓</span></a>')
        links.append("</details>")
    return "\n".join(links)


def plywood_texture():
    grain = base64.b64encode((HERE / "plywood_diff_1k.jpg").read_bytes()).decode("ascii")
    return "data:image/jpeg;base64," + grain


def playback_controls(layers, ball_icon):
    """The original two-sheet drawings have only a ball toggle."""
    icon = ('<circle cx="12" cy="12" r="9.5"/><path d="M6.5 10a6 6 0 0 1 4-3.8M4 17c7 1.8 14-4.1 15-11.2"/>'
            if ball_icon else '<path d="M2 7 12 2l10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5"/>')
    if layers:
        attributes = 'aria-label="Layers" title="Layers" aria-expanded="false" aria-controls="layer-panel"'
        rows = [f'<label><input type="checkbox" role="switch" data-part="{escape(key)}" checked>'
                f'{escape(name)}</label>' for key, name in layers.items()]
        panel = ('<div id="layer-panel" role="group" aria-label="Visible layers" hidden>\n'
                 + "\n".join(rows) + "\n</div>")
    else:
        attributes = 'aria-label="Show balls" aria-pressed="true" title="Hide balls"'
        panel = ""
    return fill(read("playback.html"), ATTRIBUTES=attributes, ICON=icon, PANEL=panel)


def build_pages(folder, controls, script, data, notes, *, title=None, badge=None, credit=False,
                reset="Reset view", overlay="", label=None, alt=None, styles="",
                layers=None, ball_icon=False, **options):
    """Render a family adapter and its data through the shared stage."""
    item = metadata(folder)
    if layers is not None:
        overlay += playback_controls(layers, ball_icon)
        script = read("playback.js") + "\n" + script
        styles += "\n" + read("playback.css")
    if item.get("finished_view"):
        script += "\n" + read("plywood.js") + "\n" + read("paint.js")
        styles += "\n" + read("finish.css")
    title = title or item["title"]
    badge = badge or item["revision"]
    attribution = ('<div class="origin">Original idea by Craig Quat '
                   '(<a href="https://www.quatprops.net/">Quatprops</a>)</div>') if credit else ""
    if not (folder / item["image"]).is_file():
        raise FileNotFoundError(folder / item["image"])
    viewer = fill(
        read("stage.html"), LABEL=escape((label or f"3D {title}.") + " " + KEYBOARD),
        POSTER=quote(item["image"]), ALT=escape(alt or f"{title} model"),
        RESET=escape(reset), OVERLAY=overlay, GUIDE=GUIDE, CONTROLS=controls,
        LIGHTING=read("lighting.html"), DISPLAY=read("display.html"),
        LICENSE=read("package/LICENSE"), THREE=embedded_three(),
        NAVIGATION=read("navigation.js"), RUNTIME=read("stage.js"), PROJECT=script,
        DATA=inline_json(data.strip()), OPTIONS=inline_json(json.dumps(dict(title=title, **options))),
    )
    notes = notes.replace("__DOWNLOADS__", downloads(folder))
    for label, name, css, body in (
        ("Inspect", "Review.html", "render.css", viewer),
        ("Design notes", "Notes.html", "notes.css", notes),
    ):
        current = ' aria-current="page"'
        extra_style = "\n" + read("related.css") if item.get("related") else ""
        if label == "Inspect" and styles:
            extra_style += "\n" + styles
        render_link = ""
        if item.get("finished_view"):
            render_link = '\n<a id="render" href="Review.html#render">Render</a>'
        related = switcher(item, name)
        if item.get("edition"):
            marker = fill(read("edition.html"), BADGE=escape(badge),
                          EDITION=escape(item["edition"].upper()), LINKS=related)
            related = ""
        else:
            marker = f"<small>{escape(badge)}</small>"
        html = fill(
            read("shell.html"), TITLE=escape(title), BADGE=marker,
            PAGE=label, STYLE=read(css) + extra_style, CONTENT=body.strip(),
            DOCUMENT=escape(f"{title} {item['edition']}" if item.get("edition") else title),
            DETAILS=attribution + related,
            INSPECT=current if label == "Inspect" else "", RENDER=render_link,
            NOTES=current if label == "Design notes" else "",
        )
        path = folder / name
        content = (html + "\n").encode()
        if not path.exists() or path.read_bytes() != content:
            path.write_bytes(content)


def assembly_pages(src, **options):
    build_pages(src.parent, read(src / "viewer.template"), read(src / "viewer.js"),
                read(src.parent / "assembly.json"), read(src / "notes.html"), **options)


def static_pages(folder):
    """Inspect an assembly without project-specific Python, HTML or JavaScript."""
    meta = metadata(folder)
    summary = escape(meta["summary"])
    notes = folder / "source/notes.html"
    controls = f'<aside><h2>{escape(meta["title"])}</h2><p>{summary}</p><a href="Notes.html">Design notes and files</a></aside>'
    body = read(notes) if notes.exists() else (
        f'<section><article><p>{summary}</p><a href="README.md">Project notes</a></article>'
        '<aside class="drawings" id="files"><h2>Files</h2>__DOWNLOADS__</aside></section>'
    )
    data = read(folder / "assembly.json")
    model = json.loads(data)
    if not model.get("parts") or not model.get("meshes"):
        raise ValueError(f"{folder} needs meshes and parts")
    for key, color, matrix in model["parts"]:
        if not isinstance(color, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
            raise ValueError(f"{folder} needs a #RRGGBB colour for {key}")
        if key not in model["meshes"] or len(matrix) != 4 or any(len(row) != 4 for row in matrix):
            raise ValueError(f"{folder} has an invalid part {key}")
    build_pages(folder, controls, read("static.js"), data, body)


if __name__ == "__main__":
    for entry in json.loads(read("viewer.json")):
        if entry.get("viewer") == "static":
            static_pages(HERE.parent.parent / entry["folder"])
