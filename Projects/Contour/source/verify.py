import json
import math

import ezdxf
import ezdxf.path
import numpy as np
import shapely as sh
from profiles import ROOT, SIZES, curve, label, specs

for name in SIZES:
    q = specs(name)
    L = q["travel"]
    w = q["width"]
    H = q["rise"]
    dxfs = sorted((ROOT / "DXF" / name).glob("*.dxf"))
    assert len(dxfs) == 18
    for f in dxfs:
        d = ezdxf.readfile(f)
        audit = d.audit()
        assert not audit.errors and not audit.fixes and d.units == 4
        m = d.modelspace()
        for e in m.query("LWPOLYLINE"):
            assert e.closed
            pts = np.array(
                [(p.x, p.y) for p in ezdxf.path.make_path(e).flattening(0.002)]
            )
            assert sh.Polygon(pts).is_valid
            if e.dxf.layer == "SLOT" and f.name.startswith("Lid"):
                tube = sh.points(np.linspace(0, L, 501) + 51, np.full(501, 56.0))
                assert sh.contains(sh.Polygon(pts), tube).all()
                assert min(sh.distance(tube, sh.LineString(pts))) > 13.997
            elif e.dxf.layer == "SLOT":
                p = next(p for p in q["paths"] if f"Insert - {label(p)} - " in f.name)
                t = np.linspace(0, L, int(L * 4) + 1)
                vals = [curve(v, L, p) for v in t]
                z, slope = np.array(vals).T
                assert z.max() <= H + 0.00001 and z.min() >= -0.00001
                pp = sh.points(t + 51, z + 66)
                assert sh.contains(sh.Polygon(pts), pp).all()
                clearance = sh.distance(pp, sh.LineString(pts)) - 10
                print(
                    name,
                    label(p),
                    f"peak slope {math.degrees(math.atan(max(abs(slope)))):.2f} degrees, clearance {clearance.min():.4f} to {clearance.max():.4f} mm",
                )
                assert clearance.min() > 0.295 and clearance.max() < 0.305
    assert (w / 2 - 14) - 9 - 6 - 27 == L / 2
    assert 58 - 50 == 110 - 102 == 8
    print(name, "passed all 18 drawings")
    data = json.loads((ROOT / "source" / (name + ".json")).read_text())
    meshes = data["meshes"]

    def bounds(k, meshes=meshes):
        a = np.array(meshes[k][0])
        return a.min(axis=0), a.max(axis=0)

    pad, top = bounds("Palm pad")
    assert np.allclose(top - pad, [150, 190, 10]) and top[2] == H + 205
    frame = max(
        bounds(k)[1][2] for k, c, g in data["parts"] if g in ("truck", "lid", "base")
    )
    assert bounds("Palm carrier")[0][2] - frame == 28
    assert bounds("Socket")[0][2] - frame == 14
    assert bounds("Socket")[0][2] - bounds("Rail block " + str(H + 126))[1][2] == 27
    assert bounds("Slider")[1][2] + H + 8 == bounds("Riser sleeve")[0][2]
    assert (
        bounds("Riser tube")[0][2] + H < bounds("Riser sleeve")[0][2]
        and bounds("Riser tube")[1][2] > frame
    )
    for axis in [0, 2]:
        assert np.allclose(
            [a[axis] for a in bounds("Front roller")],
            [b[axis] for b in bounds("Roller")],
        )
    assert np.allclose(
        np.array(meshes["Front roller"][0]) + [0, 138, 0], meshes["Roller"][0]
    )
    assert np.isclose(pad[1] - bounds("Handle")[1][1], 59, atol=0.025)
    assert bounds("Arm")[0][2] - bounds("Deck")[1][2] == 49
    assert bounds("Arm")[1][1] + 16 == bounds("Level")[0][1] - 138
    assert bounds("Arm")[0][1] - q["front"] >= 38
    assert np.isclose(q["deck"] / 2 - top[0] - L / 2, 36 if name == "Compact" else 71)
    print(
        name,
        "pad range",
        top[2],
        top[2] + H,
        "side margin",
        q["deck"] / 2 - top[0] - L / 2,
    )
