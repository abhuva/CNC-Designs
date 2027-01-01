"""Read the actual cutting files back in assembly coordinates. Units in mm."""
from itertools import product
import json

import ezdxf
from ezdxf.path import make_path
import numpy as np
import shapely as sh
from shapely.affinity import translate

from build import PROJECTS, polygons
from juggleboard_lanes import STATIONS


def long_magnets(name, width):
    """Read the actual block poses, measured from the engraved end."""
    root = PROJECTS / (name if name=="Domino-Board" else "Magnets-"+name)
    if name == "Domino-Board":
        data = json.loads((root / "source/glued.json").read_bytes())
        parts = [(key, m) for _, key, _, m in data["magnetic"]]
        origin = 0
    else:
        layout = "compact" if name == "Juggleboard" else "single"
        data = json.loads((root / "view.json").read_bytes())
        parts = [(key, m) for key, _, m, *_ in data["models"][layout]]
        origin = 480
    for key, size, depth in (("Magnet", (20, 10, 10), 8.2), ("Backer", (50, 3, 10), 14.9)):
        assert np.allclose(np.ptp(data["meshes"][key][0], axis=0), size)
        poses = [m for k, m in parts if k == key]
        ends = (-200, 0, 200) if width == 600 else (0,)
        expected = [(y+48,side*(width/2-depth),18) for y in STATIONS for side in (-1,1)]
        expected += [(x, y, 18) for x in (depth, 960-depth) for y in ends]
        actual = [(m[0][3]+origin,m[1][3],m[2][3]) for m in poses]
        assert np.allclose(sorted(actual),sorted(expected))
        for m in poses:
            at_end = abs(m[0][3]+origin-480) > 400
            assert np.allclose((m[0][1], m[1][1]), (-1, 0) if at_end else (0, 1)), (name, m)
    # The same pole points to the left on both sides. Height excludes feet.
    return {m[0][3]+origin for k,m in parts if k == "Magnet" and m[1][1] == 1}


def outlines(name, width):
    root = PROJECTS / (name if name=="Domino-Board" else "Magnets-"+name)
    if name == "Domino-Board":
        for key in ("Middle", "Bottom"):
            drawing = ezdxf.readfile(PROJECTS / "Magnets-Base/DXF" / f"R06_{key}_12mm.dxf")
            edge = next(e for e in drawing.modelspace() if e.dxf.layer == "Outside")
            yield sh.Polygon([v.xy for v in make_path(edge).flattening(.002, 12)])
        return

    folder = root / "Curved"
    plain = PROJECTS / name / "Plain"
    for drawing in ("Plain-Lower.dxf", "Top.dxf"):
        outer, = (p for p in polygons(plain / drawing) if p.bounds == (0,0,width,960))
        # Keep the original rounded corners and a straight side between the tangencies.
        radius = 20 if name == "Tracks" else 40
        for x in (0,width):
            assert outer.exterior.covers(sh.LineString([(x,radius),(x,960-radius)]))
        assert len(outer.interiors) == 4 + width//120
    assert not any("Magnet" in path.name or "Skim" in path.name for path in plain.glob("*.dxf"))
    meshes = json.loads((root / "view.json").read_bytes())["meshes"]
    for key in ("Middle", "Bottom"):
        # The Bottom DXF is already underside up. Read both drawings as cut.
        pieces = polygons(folder / f"{key}.dxf")
        bounds = (-6,0,width,960) if key == "Middle" else (0,0,width+6,960)
        panel, = (p for p in pieces if np.allclose(p.bounds, bounds))
        if key == "Middle":
            middle = panel
        if key == "Bottom":
            panel = sh.transform(panel, lambda xy: (width,0) + xy * (-1,1))
            # Only the middle layer has T pockets. Preserve the existing web
            # beside the end dowels. This is a geometry check, not a load test.
            slots = [p for p in sh.get_parts(panel.difference(middle)) if p.area > 1e-6]
            assert len(slots) == (10 if name == "Tracks" else 14)
            gap = min(slot.distance(hole) for slot in slots for hole in panel.interiors)
            assert gap >= (2.62 if name == "Tracks" else 8.69), (name, gap)
        vertices = np.array(meshes[key][0])
        for station in STATIONS:
            tip = vertices[(abs(vertices[:,0] + 480 - station) < .02) &
                           (vertices[:,1] > width/2 + 5.99)]
            assert set(tip[:,2]) == {0, 11.5 if key == "Middle" else 12}
            socket = sh.Point(width,station)
            assert abs(panel.exterior.distance(socket)-6.5)<.05
            assert min(socket.distance(ring) for ring in panel.interiors) > 17
        yield sh.Polygon(panel.exterior)


def main():
    sheets = {}
    for name, width in [("Tracks",120), ("Juggleboard",600), ("Domino-Board",120)]:
        middle, bottom = outlines(name, width)
        assert middle.symmetric_difference(bottom).area < .001
        sheets[name] = (width, middle, long_magnets(name, width))
    for left, right in product(sheets, repeat=2):
        width, receiver, magnets = sheets[left]
        _, donor, other = sheets[right]
        for offset in range(-720,721,240):
            neighbour = translate(donor,width,offset)
            assert receiver.intersection(neighbour).area < 1e-6
            # A half millimetre of play either way, then the tabs catch.
            for direction in (-1,1):
                for travel in (.44,.60):
                    overlap = receiver.intersection(translate(neighbour,0,direction*travel))
                    assert (overlap.area>1e-6) == (travel>.5), (left,right,offset,travel)
            matches = set(STATIONS) & {y+offset for y in STATIONS}
            assert len(matches) == len(magnets & {y+offset for y in other}) == 4-abs(offset)//240
            for y in matches:
                tip = sh.Point(width-5.9,y)
                assert neighbour.contains(tip) and not receiver.contains(tip)
    print("Both lower sheets match. All nine pairings fit at every 240 mm offset.")


if __name__ == "__main__":
    main()
