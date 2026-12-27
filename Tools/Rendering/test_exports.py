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


def check_family(family, projects):
    with TemporaryDirectory() as temp, ZipFile(ROOT / f"site/files/{family}/{family}.zip") as archive:
        pages = [f"{item['folder']}/{page}" for item in projects for page in ("Review.html", "Notes.html")]
        assert len(archive.namelist()) == len(set(archive.namelist())), family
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
                commands.add(("source/originals/viewer.py",))
            elif item.get("viewer") == "static":
                commands.add(("source/viewer_pages.py",))
            else:
                commands.add(("source/viewer.py", *item.get("viewer_args", [])))
        for command in sorted(commands):
            subprocess.run([sys.executable, *command], cwd=folder, check=True)
        for page in pages:
            generated = (Path(temp) / page).read_bytes()
            assert generated == archive.read(page) == (ROOT / "Projects" / page).read_bytes(), page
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
    for family, entries in families.items():
        check_family(family, entries)
    print(f"Rebuilt {len(projects)} viewers and notes from {len(families)} independent ZIPs.")


if __name__ == "__main__":
    main()
