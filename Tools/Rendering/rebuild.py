"""Generate all offline pages from the catalogue and existing geometry."""
from pathlib import Path
import subprocess
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[2]


def rebuild(projects):
    from viewer_pages import static_pages
    for project in projects:
        folder = project["folder"]
        print(f"Building {folder}", flush=True)
        if project.get("archive") or project.get("viewer") == "originals":
            command = ["Tools/Originals/viewer.py", folder]
        elif project.get("viewer") == "static":
            static_pages(ROOT / "Projects" / folder)
            continue
        else:
            family = folder.split("/")[0]
            command = [f"Projects/{family}/source/viewer.py", *project.get("viewer_args", [])]
        subprocess.run([sys.executable, *command], cwd=ROOT, check=True)
    print(f"Built {len(projects)} viewers with design notes.")


def main():
    with (ROOT / "website/catalog.toml").open("rb") as source:
        projects = tomllib.load(source)["project"]
    rebuild(projects)


if __name__ == "__main__":
    main()
