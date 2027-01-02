"""Assemble the public catalogue from the versioned project files."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, quote, unquote
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tomllib

import yaml
from jinja2 import Template

WEB = Path(__file__).resolve().parent
ROOT = WEB.parent
DOCS = WEB / "generated"
SITE = ROOT / "site"
REPO = "https://github.com/abhuva/CNC-Designs"
PROJECTS = ROOT / "Projects"
sys.path.insert(0, str(ROOT / "Tools/Rendering"))
from rebuild import rebuild
from viewer_pages import BUILDER_FILES, FINISH_FILES, RELATIONS, SITE as PUBLIC_SITE, family_links, group_label, switcher

data = tomllib.loads((WEB / "catalog.toml").read_text(encoding="utf-8"))
catalog = data["project"]
categories = data["categories"]
routes = {item["folder"]: item["slug"] for item in catalog}
tracked = subprocess.check_output(
    ["git", "ls-files", "-z", "--", "Projects"], cwd=ROOT
).decode().split("\0")
tracked = [ROOT / f for f in tracked if f]


def read(path):
    return path.read_text(encoding="utf-8-sig").strip()


def write_page(slug, title, body, **meta):
    directory = DOCS / slug
    directory.mkdir(parents=True, exist_ok=True)
    front = yaml.safe_dump(dict(title=title, **meta), allow_unicode=True, sort_keys=False)
    (directory / "index.md").write_text(f"---\n{front}---\n\n{body}\n", encoding="utf-8")


def project_notes(folder):
    """Keep local CAD/viewer links and route source references to GitHub."""
    path = PROJECTS / folder
    text = read(path / "README.md").split("\n", 1)[1]
    def link(match):
        href = match[1]
        url = urlsplit(href)
        # A family ZIP has no sibling folders. Keep its cross-project links online,
        # and resolve those same links locally in the generated catalogue.
        if href.startswith(PUBLIC_SITE):
            route = href.removeprefix(PUBLIC_SITE).rstrip("/")
            if route in routes.values():
                return f"](../{route}/index.md)"
        if href.startswith("#"):
            return "](" + re.sub("-+", "-", href) + ")"
        if url.scheme or not url.path:
            return match[0]
        dest = (path / unquote(url.path)).resolve()
        name = dest.relative_to(PROJECTS).as_posix()
        if not dest.exists():
            raise FileNotFoundError(name)
        if name.endswith("/README.md"):
            route = routes[dest.parent.relative_to(PROJECTS).as_posix()]
            target = f"../{route}/index.md" + ("#" + url.fragment if url.fragment else "")
        elif dest.is_dir() or "/source/" in name or dest.suffix == ".json":
            kind = "tree" if dest.is_dir() else "blob"
            target = f"{REPO}/{kind}/main/Projects/{name}"
        else:
            target = "../files/" + quote(name)
            if url.fragment:
                target += "#" + url.fragment
        return "](" + target + ")"
    return re.sub(r"\]\(([^)]+)\)", link, text).strip()


def generate():
    projects = [item for item in catalog if not item.get("parent")]
    parents = {p["slug"]: p for p in projects}
    slugs = [p[key] for p in catalog for key in ("slug", "permalink") if key in p]
    if len(set(slugs)) != len(slugs) or len(routes) != len(catalog):
        raise ValueError("Duplicate catalogue slug, permalink or project folder")
    for item in projects:
        tags = item.get("categories", [])
        if not tags or len(set(tags)) != len(tags) or not set(tags) <= categories.keys():
            raise ValueError(f"Check catalogue categories for {item['slug']}: {tags}")
        item["category_names"] = [categories[tag] for tag in tags]
        # A new draft doesn't erase an earlier physical build.
        versions = [v for v in catalog if v.get("parent") == item["slug"] and v.get("relation") == "version"]
        item["built"] = any(v.get("released") for v in [item, *versions])
        if versions or item.get("edition"):
            ids = [v.get("edition") for v in [item, *versions]]
            if (not versions or not item.get("permalink") or len(set(ids)) != len(ids)
                    or not all(v and re.fullmatch(r"[a-zA-Z0-9._-]+", v) for v in ids)):
                raise ValueError(f"Check edition IDs and permalink for {item['slug']}")
    for item in catalog:
        folder = item["folder"]
        item["family"] = folder.split("/")[0]
        if item.get("parent"):
            parent = parents.get(item["parent"])
            if (not parent or parent["folder"] != item["family"] or "/" not in folder
                    or item.get("relation") not in RELATIONS):
                raise ValueError(f"Check parent, folder and relation for {folder}")
        item["related"] = family_links(catalog, item)
        if item["related"]:
            item["group_label"] = group_label(item["related"])
        item["files"] = "files/" + folder
        drawings = PROJECTS / folder / item.get("drawings_dir", "DXF")
        item["has_dxf"] = any(path.suffix.lower() == ".dxf" and path.is_relative_to(drawings)
                              for path in tracked)
        item.setdefault("archive", False)
        item.setdefault("released", False)
        item.setdefault("status", "Original drawings" if item["archive"] else "Workshop test pending")
        if item["archive"]:
            root = PROJECTS / folder
            manifest = root / "Originals.json"
            records = json.loads(read(manifest))
            files = [root / entry["file"] for entry in records]
            expected = {p for p in tracked if p.is_relative_to(root / "DXF") and p.suffix.lower() == ".dxf"}
            if manifest not in tracked or not expected or set(files) != expected or len(files) != len(expected):
                raise ValueError(f"{folder} DXF inventory differs from Git")
            for path, entry in zip(files, records):
                if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
                    raise ValueError(f"Original DXF changed: {path.name}")
            item["drawings"] = [entry["file"] for entry in records]
        elif "drawings_dir" in item:
            root = PROJECTS / folder
            item["drawings"] = sorted(p.relative_to(root).as_posix() for p in tracked
                                      if p.parent == root / item["drawings_dir"] and p.suffix.lower() == ".dxf")
            if not item["drawings"]:
                raise ValueError(f"No drawings for {folder}")
        if "drawings" in item:
            item["drawings"] = [{"href": quote(f), "name": Path(f).name} for f in item["drawings"]]
        for asset in (item["image"], "Review.html", "Notes.html", "README.md"):
            if PROJECTS / folder / asset not in tracked:
                raise ValueError(f"{folder}/{asset} is missing from Git")
    groups = [
        dict(stage=stage, title=title, projects=[p for p in projects if p["built"] == released])
        for stage, title, released in (("built", "Finished builds", True), ("draft", "Drafts", False))
    ]
    filters = [{"key": key, "name": label} for key, label in categories.items()]
    featured = next(p for p in projects if p["slug"] == "marble-plate")
    write_page("", "EigenArts sketchbook", "", kind="home", groups=groups, categories=filters,
               featured=featured)
    games = json.loads(read(WEB / "shop/games.json"))
    for lang, slug, name in (("en", "learn", "Learn & play"), ("de", "spielen", "Spielen & lernen")):
        write_page(slug, name, "", kind="learn", games=games, lang=lang)
    for item in catalog:
        body = project_notes(item["folder"])
        body = re.sub(r"^!\[.*?\]\(" + re.escape("../" + item["files"] + "/" + item["image"]) + r"\)$", "", body, flags=re.M)
        title = item["title"] + (" " + item["edition"] if "edition" in item else "")
        write_page(item["slug"], title, body, kind="project", design=item)
    # Drop the old generated page when rebuilding an existing checkout.
    (DOCS / "workshop/index.md").unlink(missing_ok=True)
    about = read(WEB / "about.md")
    write_page("about", "About", about, kind="about", description=about.split("\n", 1)[0])
    credits = read(ROOT / "CREDITS.md").split("\n", 1)[1].replace("(LICENSE)", f"({REPO}/blob/main/LICENSE)")
    write_page("credits", "Licence and credits", credits, kind="credits")


def viewer_sources(bundle, family, entries):
    """Include just the dependencies needed to rebuild this family's offline pages."""
    dest = f"{family}/source/"
    cord = ("Cord-Tracks","Cord-Domino","Cord-Curved-Tracks","Cord-Pendulum")
    if family == "Cord-Shop":
        from build_shop import models
        bundle.writestr(dest+"models.js",models())
        for name in ("index.html","games.json","products.js","model.js","sets.js","de.js","qrcode.js","shop.js","shop.css"):
            bundle.write(WEB/"shop"/name,dest+name)
        for name in ("EigenArts.svg","EigenArts-mark.svg"):
            bundle.write(ROOT/"Branding"/name,dest+name)
        bundle.write(ROOT/"Tools/Cord/wrap.js",dest+"wrap.js")
        bundle.write(ROOT/"Tools/Rendering/plywood.js",dest+"plywood.js")
    if family in cord:
        for other in cord:
            if other != family:
                bundle.write(PROJECTS / other / "view.json",dest+other+".json")
        for name in ("motion.js","controls.html","lanes.py","wrap.js"):
            bundle.write(ROOT / "Tools/Cord" / name,dest+name)
        bundle.write(ROOT / "Tools/Originals/finish.js",dest+"finish.js")
        bundle.write(ROOT / "Tools/DXF/cord_joint.py",dest+"cord_joint.py")
    sources = list(BUILDER_FILES)
    if any(entry.get("finished_view") for entry in entries):
        sources.extend(FINISH_FILES)
    for name in sources:
        bundle.write(ROOT / "Tools/Rendering" / name, dest + name)
    fields = ("folder", "title", "image", "revision", "summary", "archive", "viewer", "viewer_args",
              "related", "edition", "notes_file", "finished_view")
    manifest = [{k: entry[k] for k in fields if k in entry} for entry in entries]
    bundle.writestr(dest + "viewer.json", json.dumps(manifest, indent=2))
    if family in ("Domino-Board", "Magnets-Base"):
        bundle.write(PROJECTS / "Magnets-Tracks/view.json", dest + "track.json")
        for name in ("round_tabs.py", "magnet_joint.py"):
            bundle.write(ROOT / "Tools/DXF" / name, dest + name)
    if family == "Magnets-Base":
        shared = PROJECTS / "Domino-Board/source"
        for name in ("domino_viewer.py", "viewer.template", "viewer.js", "glued.json", "dock-sections.html"):
            bundle.write(shared / name, dest + name)
    if any(entry.get("viewer") == "automata" for entry in entries):
        shared = ROOT / "Tools/Automata"
        for name in ("workshop.py", "automata_studio.py", "automata_view.py", "automata.template",
                     "automata.js", "drive.py"):
            bundle.write(shared / name, dest + name)
    originals = [entry for entry in entries if entry["archive"] or entry.get("viewer") == "originals"]
    if originals:
        shared = ROOT / "Tools/Originals"
        names = ["viewer.py", "viewer.template", "viewer.js", "juggleboard.template", "juggleboard.js"]
        if any(item["folder"].startswith("Magnets-") for item in originals):
            names.append("lane-sets.html")
        if any(item.get("finished_view") for item in originals):
            names.append("lane-contact.html")
            names.extend(["finish.js", "finish-controls.html", "picker.js"])
        names.extend(item.get("notes_file", Path(item["folder"]).name + "-notes.html") for item in originals)
        for name in names:
            bundle.write(shared / name, dest + "originals/" + name)


def edition_zip(target, family, item, files, children):
    """Include just one edition. Links to other editions open the hosted viewer."""
    solo = dict(item, related=[dict(link, online=link["folder"] != item["folder"])
                               for link in item["related"]])
    with ZipFile(target / f"{family}-{item['edition']}.zip", "w", ZIP_DEFLATED) as bundle:
        for path, relative in files:
            # Both Domino editions use the same generator and viewer code.
            if family == "Domino-Board" and relative.parent == Path(family, "source"):
                if relative.suffix != ".json" or ((relative.name == "glued.json") == (item["edition"] == "R06")):
                    bundle.write(path, relative.as_posix())
                continue
            if not relative.is_relative_to(item["folder"]) or any(relative.is_relative_to(c) for c in children):
                continue
            if path.name in ("Review.html", "Notes.html"):
                old = switcher(item, path.name).encode()
                new = switcher(solo, path.name).encode()
                content = path.read_bytes()
                if not old or content.count(old) != 1:
                    raise ValueError(f"Missing edition selector in {path}")
                bundle.writestr(relative.as_posix(), content.replace(old, new))
            else:
                bundle.write(path, relative.as_posix())
        viewer_sources(bundle, family, [solo])
        for name in ("LICENSE", "CREDITS.md"):
            bundle.write(ROOT / name, family + "/" + name)


def hosted_viewer(page, home, slug):
    """Keep the ZIP self-contained, but let the site paint before the meshes arrive."""
    assets = DOCS / "files/viewer"
    assets.mkdir(exist_ok=True)

    def external(script):
        # Preserve classic script scope and order. Identical scripts (including
        # Three.js and its licence) share a cache entry across projects.
        source = script[1]
        name = hashlib.sha256(source).hexdigest()[:24] + ".js"
        target = assets / name
        if not target.exists():
            target.write_bytes(source)
        return f'<script defer src="{home}files/viewer/{name}"></script>'.encode()

    page = re.sub(rb"<script>(.*?)</script>", external, page, flags=re.S)
    poster = f"studio/previews/{slug}.webp"
    image = re.search(rb'<img id="fallback" hidden [^>]+>', page)
    if not image or b'<script defer src=' not in page:
        raise ValueError(f"Missing viewer or preview in {slug}")
    tag = image[0].replace(b' hidden ', b' fetchpriority="high" ')
    # Older editions without catalogue cards keep their own cover.
    if (WEB / "assets/previews" / f"{slug}.webp").is_file():
        tag = re.sub(rb'src="[^"]+"', f'src="{home}{poster}"'.encode(), tag)
    return page.replace(image[0], tag + (WEB / "theme/viewer-preview.html").read_bytes(), 1)


def bundle():
    # Build only the current files. Old project paths are restored explicitly below.
    files_dir = DOCS / "files"
    if files_dir.is_dir() and files_dir.resolve() == WEB / "generated/files":
        shutil.rmtree(files_dir)
    families = {}
    for item in catalog:
        families.setdefault(item["family"], []).append(item)
    files = {family: [] for family in families}
    for path in tracked:
        relative = path.relative_to(PROJECTS)
        if relative.parts[0] in files:
            files[relative.parts[0]].append((path, relative))
    for family, entries in families.items():
        target = DOCS / "files" / family
        target.mkdir(parents=True, exist_ok=True)
        for item in entries:
            if item.get("edition"):
                children = [v["folder"] for v in entries if v.get("parent") == item["slug"]]
                edition_zip(target, family, item, files[family], children)
        with ZipFile(target / (family + ".zip"), "w", ZIP_DEFLATED) as bundle:
            for path, relative in files[family]:
                bundle.write(path, relative.as_posix())
                if "source" not in relative.parts and path.suffix.lower() in (
                    ".step", ".stl", ".dxf", ".csv", ".html", ".png", ".svg", ".jpg", ".webp", ".txt", ".pdf"
                ):
                    out = DOCS / "files" / relative
                    out.parent.mkdir(parents=True, exist_ok=True)
                    if path.name in ("Review.html", "Notes.html"):
                        # Downloads retain the public URL. Hosted viewers also work on local previews.
                        home = Path(os.path.relpath(DOCS, out.parent)).as_posix() + "/"
                        link = f'class="viewer-home" href="{PUBLIC_SITE}"'.encode()
                        viewer = path.read_bytes()
                        if viewer.count(link) != 1:
                            raise ValueError(f"{relative} needs a single link to the home page")
                        route = routes[relative.parent.as_posix()]
                        if path.name == "Notes.html":
                            viewer = viewer.replace(b'href="README.md"', f'href="{home}{route}/"'.encode())
                        else:
                            if family == "Cord-Shop":
                                viewer = viewer.replace(PUBLIC_SITE.encode(), home.encode())
                            viewer = hosted_viewer(viewer, home, route)
                        # Only the full site contains the companion project's viewer and notes.
                        viewer = viewer.replace(f'href="{PUBLIC_SITE}files/'.encode(), f'href="{home}files/'.encode())
                        out.write_bytes(viewer.replace(link, f'class="viewer-home" href="{home}"'.encode()))
                    else:
                        shutil.copyfile(path, out)
            viewer_sources(bundle, family, entries)
            for name in ("LICENSE", "CREDITS.md"):
                bundle.write(ROOT / name, family + "/" + name)
    studio = DOCS / "studio"
    for old in ("eigenarts.png", "eigenarts-plain.png"):
        (studio / old).unlink(missing_ok=True)
    shutil.copytree(WEB / "assets", studio, dirs_exist_ok=True)
    shutil.copyfile(ROOT / "Branding/EigenArts.svg", studio / "eigenarts.svg")


def workshop_page():
    """Publish the same viewer at its own URL, keeping project and ZIP paths intact."""
    path = SITE / "workshop/index.html"
    path.parent.mkdir(parents=True, exist_ok=True)
    html = read(SITE / "files/Cord-Shop/Review.html")
    html = re.sub(r'<div class="wrap project-bar">.*?</div>', '', html, flags=re.S)
    html = html.replace('src="../../', 'src="../')
    html = html.replace('data-media=""', 'data-media="../files/Cord-Shop/"')
    html = html.replace('data-root="../../"', 'data-root="../"')
    html = html.replace('href="../../', 'href="../')
    html = re.sub(r'src="([a-z]+\.webp)"', r'src="../files/Cord-Shop/\1"', html)
    html = html.replace('href="Notes.html"', 'href="../files/Cord-Shop/Notes.html"')
    # Reuse the signature animation without embedding it in the offline assembly.
    capy = Template(read(WEB / "theme/capybara.html")).render()
    html = html.replace('alt="EigenArts"></a>', 'alt="EigenArts">' + capy + '</a>', 1)
    html = html.replace('</head>', '<script defer src="../studio/capybara.js"></script></head>')
    path.write_text(html, encoding="utf-8")


def hexa_redirects():
    """Keep the original project and its Patterns bookmark usable after the split."""
    for old, parcours, mini in (
        ("hexa/index.html", "../hexa-parcours/", "../hexa-mini/"),
        ("files/Hexa/Review.html", "../HEXA-Parcours/Review.html", "../HEXA-Mini/Review.html"),
        ("files/Hexa/Notes.html", "../HEXA-Parcours/Notes.html", "../HEXA-Mini/Notes.html"),
    ):
        path = SITE / old
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            '<!doctype html><html lang="en"><meta charset="utf-8"><title>HEXA</title>'
            f'<a id="course" href="{parcours}">HEXA Parcours</a> · '
            f'<a id="mini" href="{mini}">HEXA Mini</a>'
            '<script>location.replace(document.getElementById('
            '["#patterns","#hexa-patterns"].includes(location.hash) ? "mini" : "course").href)</script></html>',
            encoding="utf-8",
        )

    # Retain both project folders for existing links to the combined download.
    with ZipFile(SITE / "files/Hexa/Hexa.zip", "w", ZIP_DEFLATED) as combined:
        for family in ("HEXA-Parcours", "HEXA-Mini"):
            with ZipFile(SITE / "files" / family / (family + ".zip")) as source:
                for name in source.namelist():
                    with source.open(name) as part, combined.open(name, "w") as out:
                        shutil.copyfileobj(part, out)


def renamed_projects():
    """Keep earlier project bookmarks and downloads working on GitHub Pages."""
    for item in catalog:
        if item.get("permalink"):
            target = SITE / item["permalink"]
            target.mkdir(exist_ok=True)
            shutil.copyfile(SITE / item["slug"] / "index.html", target / "index.html")
    # Keep earlier Domino CAD download URLs available after archiving the removable frame.
    domino = SITE / "files/Domino-Board"
    for asset in (domino / "R05").rglob("*"):
        dest = domino / asset.relative_to(domino / "R05")
        if asset.is_file() and asset.suffix.lower() in (".step", ".dxf", ".png", ".svg") and not dest.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(asset, dest)
    # Before the split, both halves of the R06 assembly lived under Domino.
    base = SITE / "files/Magnets-Base"
    for folder in (base / "DXF", base / "With-Domino"):
        for asset in folder.rglob("*.dxf"):
            target = domino / "DXF" / asset.relative_to(folder)
            if not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(asset, target)
    for folder, stem in ((base, "Magnetic_base_R06"), (base / "With-Domino", "Domino_R06")):
        for asset in folder.glob(stem + ".*"):
            shutil.copyfile(asset, domino / asset.name)
    # Previously published direct links to the original Compact and Modular drawings.
    for family in ("Juggleboard", "Tracks"):
        board = SITE / "files" / family
        # Earlier magnetic v2 links used Curved/. The plain drawings use Plain/.
        magnetic = SITE / "files" / ("Magnets-" + family)
        shutil.copytree(magnetic / "Curved", board / "Curved", dirs_exist_ok=True)
        for image in [*magnetic.glob("Lanes-*.webp"), *magnetic.glob("Joined.png")]:
            shutil.copyfile(image, board / image.name)
        if family == "Tracks":
            shutil.copyfile(board / "Plain/Plain-Lower.dxf", board / "Curved/Plain-Lower.dxf")
        shutil.copytree(board / "v1.0/DXF", board / "DXF", dirs_exist_ok=True)
        shutil.copyfile(board / "v1.0/Read Me.txt", board / "Read Me.txt")
    for old, new, title in (("Cascade", "Tower", "Tower"),
                            ("Pole-Flip", "Three-Gear-Cascade", "Three-Gear Cascade")):
        source, target = SITE / "files" / new, SITE / "files" / old
        target.mkdir(parents=True, exist_ok=True)
        pages = [(SITE / old.lower() / "index.html", f"../{new.lower()}/")]
        for page in ("Review.html", "Notes.html"):
            if (source / page).exists():
                pages.append((target / page, f"../{new}/{page}"))
        shutil.copyfile(source / f"{new}.zip", target / f"{old}.zip")
        if old == "Pole-Flip":
            for asset in ("Parts.csv", "Setup.svg", f"{new}.step", f"{new}.png"):
                shutil.copyfile(source / asset, target / asset.replace(new, old))
            shutil.copytree(source / "DXF", target / "DXF", dirs_exist_ok=True)
        for path, url in pages:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(
                f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{title}</title>'
                f'<meta http-equiv="refresh" content="0;url={url}">'
                f'<a href="{url}">Open {title}</a></html>',
                encoding="utf-8",
            )


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs = []
        self.ids = set()
        self.current = []
        self.lights = []

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "a" and values.get("aria-current") == "page":
            self.current.append(values.get("href"))
        if "data-lighting" in values:
            self.lights.append(values["data-lighting"])
        if "id" in values:
            self.ids.add(values["id"])
        for attr in ("href", "src"):
            if attr in values:
                self.refs.append(values[attr])


def verify():
    pages = {}
    companions = [SITE / "files" / item["folder"] / name
                  for item in catalog for name in ("Review.html", "Notes.html")]
    for page in [SITE / "index.html", *SITE.glob("*/index.html"), *companions]:
        parser = Links()
        parser.feed(read(page))
        pages[page.resolve()] = parser
    errors = []
    for page, tags in pages.items():
        if page.name in ("Review.html", "Notes.html"):
            if tags.current != [page.name] or not {"Review.html", "Notes.html"}.issubset(tags.refs):
                errors.append(f"Check the page navigation in {page}")
            if page.name == "Review.html" and tags.lights != ["studio"]:
                errors.append(f"Check lighting controls in {page}")
        for ref in tags.refs:
            url = urlsplit(ref)
            if url.scheme or url.netloc:
                continue
            path = (page.parent / unquote(url.path)).resolve() if url.path else page
            if path.is_dir():
                path /= "index.html"
            if not path.is_relative_to(SITE) or not path.is_file():
                errors.append(f"{page.name} in {page.parent.name} -> {ref}")
            elif url.fragment and path in pages and url.fragment not in pages[path].ids:
                errors.append(f"Missing anchor {ref} from {page.parent.name}")
    if errors:
        raise ValueError("\n".join(errors))
    print(f"Checked {len(pages)} site pages and their local links.")


if __name__ == "__main__":
    os.chdir(ROOT)
    rebuild(catalog)
    generate()
    bundle()
    subprocess.run([sys.executable, "-m", "zensical", "build", "--clean", "--strict"], check=True)
    renamed_projects()
    hexa_redirects()
    workshop_page()
    verify()
