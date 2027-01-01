import json
from pathlib import Path
import sys

src = Path(__file__).resolve().parent
if not (src / "viewer_pages.py").is_file():
    sys.path.insert(0, str(src.parents[2] / "Tools/Rendering"))
from viewer_pages import SITE, build_pages, plywood_texture, read


def build(folder, *, previous=False, base_project=False):
    data = json.loads(read(src / ("magnetic.json" if previous else "glued.json")))
    bearing = data.pop("bearing", None)
    data["removable"] = previous
    if previous:
        legacy = json.loads(read(src / "assembly.json"))
        data["meshes"].update(legacy.pop("meshes"))
        for field, value in legacy.items():
            data.setdefault(field, value)
    # Reuse the actual single Track at the joint. The ZIP carries the same reference.
    track = json.loads(read(src / "track.json" if (src / "viewer_pages.py").is_file()
                            else src.parents[1] / "Magnets-Tracks/view.json"))
    data["finish"] = dict(grain=plywood_texture())
    data["track"] = []
    for index, (key, material, matrix, _, role, *rest) in enumerate(track["models"]["single"]):
        if role == "ball":
            continue
        color = {"wood":"Maple", "magnet":material, "dowel":"Hub"}[role]
        matrix[0][3] += 480
        data["meshes"]["Track"+key] = track["meshes"][key]
        data["track"].append([f"Track_{index}", "Track"+key, color, matrix])
    data["track"].extend(part for part in data["magnetic"] if part[1] == "Foot")
    for vertices, _ in data["meshes"].values():
        for point in vertices:
            point[:] = [round(x, 5) for x in point]
    layers = dict(Card="Cards", Casing="Casing")
    if previous:
        layers["Key"] = "Sliders"
    else:
        layers["Cheek"] = "End stops"
    layers["Top"] = "Top" if previous else "Deck"
    if not previous:
        layers["Cover"] = "Cover"
    layers.update(Middle="Middle", Bottom="Bottom", Magnet="Magnets", Pin="Dowels", Foot="Feet")
    if not previous:
        layers.pop("Pin")
        layers.update(Clip="Z hooks", Catch="Ball catch")
    controls = read(src / "viewer.template")
    controls = controls.replace("__SECTIONS__", "" if previous else read(src / "dock-sections.html"))
    if not previous:
        controls = controls.replace("Three layers of 12 mm plywood", "12 mm deck · Optional 25 mm base")
    first = '<option value="alone">One lane</option>'
    link = '<a id="hinge" data-only="inspect" href="Hinge.html">Check the hinge fit →</a>'
    if not previous:
        single = '<option id="solo" value="solo">Domino on its own</option>'
        base = '<option id="base" value="base">Magnets Base</option>'
        first = (base if base_project else single) + '<option value="alone">Domino on Magnets Base</option>'
        if base_project:
            link = f'<a href="{SITE}files/Domino-Board/Notes.html">Domino design notes ↗</a>'
    controls = controls.replace("__FIRST__", first).replace("__LINK__", link)
    controls = controls.replace("__PART__", "Magnets Base" if base_project else "One lane")
    controls = controls.replace("__DETAILS__", read(src / "removable.html") if previous else
                                (single if base_project else base) + '''<optgroup label="Attaching Domino">
    <option id="dock" value="dock">Attach the lane</option>
    <option id="hook" value="hook">Z hook</option>
    <option id="catch" value="catch">Spring catch</option>
    </optgroup>
    <option id="stop" value="stop">End stop</option>
    <optgroup label="Join two Domino lanes">
    <option id="pair" value="pair">Side by side</option>
    <option id="stagger" value="stagger">Half-length offset</option>
    <option id="socket" value="socket">Open socket · underside</option>
    </optgroup>''')
    controls = controls.replace("__SIZE__", "120 × 960 mm body · 6 mm tabs" if base_project else "120 × 960 mm")
    if base_project:
        controls = controls.replace("12 mm deck · Optional 25 mm base","Two 12 mm sheets and a 1 mm birch cover")
        note = "Choose Attach the lane to see how Domino fits on the base."
        notes = read(folder / "source/notes.html")
    else:
        note = ("Both sliders stay inside the base when you take the frame off." if previous else
                "Domino stands on eight feet. Choose Attach the lane to see it slide onto Magnets Base.")
        notes = read(src / ("notes.html" if previous else "glued-notes.html"))
        hinge = read(src / "Hinge.html")
        if not previous:
            hinge = hinge.replace("R05", "R06").replace("Offset half-holes can still pinch the disc.",
                                                      "Check that the disc turns freely after finishing the bore.")
            study = read(src / "bearing.html").replace("__BEARING__", json.dumps(bearing))
            hinge = hinge.replace("</html>", study + "</html>")
        (folder / "Hinge.html").write_text(hinge+"\n", encoding="utf8", newline="\n")
    controls = controls.replace("__FRAME_NOTE__", note)
    build_pages(folder, controls, read(src / "viewer.js"),
                json.dumps(data, separators=(",", ":")), notes,
                credit=not base_project, pitch=[-1.54, 1.54], reset="Reset", badge="Draft", layers=layers)
