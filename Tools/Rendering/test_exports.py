"""Rebuild every download in isolation, without access to the exported HTML."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import tomllib
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]


def check_family(family, projects, edition=None):
    name = f"{family}-{edition}" if edition else family
    with TemporaryDirectory() as temp, ZipFile(ROOT / f"site/files/{family}/{name}.zip") as archive:
        pages = [f"{item['folder']}/{page}" for item in projects for page in ("Review.html", "Notes.html")]
        assert len(archive.namelist()) == len(set(archive.namelist())), family
        assert {f for f in archive.namelist() if f.endswith(("/Notes.html", "/Review.html"))} == set(pages)
        if edition:
            item = projects[0]
            drawings = Path(item["folder"]) / item.get("drawings_dir", "DXF")
            expected = {p.relative_to(ROOT / "Projects").as_posix()
                        for p in (ROOT / "Projects" / drawings).rglob("*.dxf")}
            assert {f for f in archive.namelist() if f.lower().endswith(".dxf")} == expected
            assert all(archive.read(f) == (ROOT / "Projects" / f).read_bytes() for f in expected)
        license_text = archive.read(f"{family}/source/package/LICENSE")
        assert license_text == (ROOT / "Tools/Rendering/package/LICENSE").read_bytes()
        # Generate from scratch, even when a previous export would have been available.
        archive.extractall(temp, members=[name for name in archive.namelist() if name not in pages])
        folder = Path(temp) / family
        commands = set()
        for item in projects:
            if item.get("archive"):
                base = Path(temp) / item["folder"]
                for entry in json.loads((base / "Originals.json").read_bytes()):
                    assert sha256((base / entry["file"]).read_bytes()).hexdigest() == entry["sha256"]
            if item.get("archive") or item.get("viewer") == "originals":
                commands.add(("source/originals/viewer.py",))
            elif item.get("viewer") == "static":
                commands.add(("source/viewer_pages.py",))
            else:
                commands.add(("source/viewer.py", *item.get("viewer_args", [])))
        for command in sorted(commands):
            subprocess.run([sys.executable, *command], cwd=folder, check=True)
        for page in pages:
            generated = (Path(temp) / page).read_bytes()
            assert generated == archive.read(page), page
            if edition:
                assert b'class="related"' in generated and ' ↗</a>'.encode() in generated, page
            else:
                assert generated == (ROOT / "Projects" / page).read_bytes(), page
            if page.endswith("/Review.html"):
                assert license_text.replace(b"\r\n", b"\n").strip() in generated, page
                assert b'console.warn(\'Scripts "build/three.js"' not in generated, page
                assert generated.count(b'const viewer = mountViewer(') == 1, page


def main():
    with (ROOT / "website/catalog.toml").open("rb") as source:
        projects = tomllib.load(source)["project"]
    families = {}
    for item in projects:
        families.setdefault(item["folder"].split("/")[0], []).append(item)
    downloads = len(families)
    for family, entries in families.items():
        check_family(family, entries)
        for item in entries:
            if item.get("edition"):
                check_family(family, [item], item["edition"])
                downloads += 1
    print(f"Rebuilt {len(projects)} viewers and notes from {downloads} independent ZIPs.")


if __name__ == "__main__":
    main()
