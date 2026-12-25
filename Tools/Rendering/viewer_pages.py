"""Shared offline pages for the catalogue and individual project downloads."""
from html import escape
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent


def read(name):
    return (HERE / name).read_text(encoding="utf-8").strip()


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


def build_pages(folder, title, badge, viewer, notes, *, credit=False):
    """Use one header and two independent documents. Only Render embeds WebGL."""
    shell = read("shell.html").replace("__TITLE__", escape(title)).replace("__BADGE__", escape(badge))
    attribution = ('<div class="origin">Original idea by Craig Quat '
                   '(<a href="https://www.quatprops.net/">Quatprops</a>)</div>') if credit else ""
    shell = shell.replace("__CREDIT__", attribution)
    controls = read("lighting.html")
    if "__DISPLAY__" in viewer:
        viewer = viewer.replace("__DISPLAY__", controls + "\n" + read("display.html"))
    elif "__LIGHTING__" in viewer:
        viewer = viewer.replace("__LIGHTING__", controls)
    else:
        raise ValueError(f"{title} needs lighting controls")
    notes = notes.replace("__DOWNLOADS__", downloads(folder))
    for label, name, css, body in (
        ("Render", "Review.html", "render.css", viewer),
        ("Design notes", "Notes.html", "notes.css", notes),
    ):
        html = shell.replace("__PAGE__", label).replace("__STYLE__", read(css))
        current = ' aria-current="page"'
        html = html.replace("__RENDER__", current if label == "Render" else "")
        html = html.replace("__NOTES__", current if label == "Design notes" else "")
        (folder / name).write_bytes((html.replace("__CONTENT__", body.strip()) + "\n").encode())
