"""Contour R04. One independent slide per hand. All lengths in mm."""

import math
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
SIZES = {"Compact": (300, 80, 364, -268, 12), "Large": (600, 300, 440, -304, 16)}
PALETTE = {
    "maple": 0xE6B479,
    "light": 0xF5D39C,
    "walnut": 0x875032,
    "teal": 0x087D78,
    "ink": 0x13383D,
    "red": 0xE95A2E,
    "copper": 0xFF9928,
    "steel": 0x94A9B5,
    "brass": 0xCD8C36,
    "ivory": 0xFFF0CC,
    "black": 0x252928,
}


def specs(name):
    w, H, d, y0, rod = SIZES[name]
    return {
        "name": name,
        "deck": w + (110 if name == "Compact" else 180),
        "width": w,
        "rise": H,
        "depth": d,
        "front": y0,
        "rod": rod,
        "travel": w - 112,
        "paths": [(0, 0)]
        + [(r, 0) for r in ([20, 40, 80] if H == 80 else [200, 250, 300])]
        + ([(24, 1), (12, 2), (8, 3)] if H == 80 else [(80, 1), (48, 2), (32, 3)]),
    }


def label(p):
    h, n = p
    return ("Level" if h == 0 else f"Rise {h}") if not n else f"{n}x wave {h}"


def curve(t, L, p):
    """Height and signed derivative at distance t from the left buffer."""
    h, n = p
    if n:
        a = 2 * math.pi * n * min(1, max(0, t / L))
        return h * (1 - math.cos(a)) / 2, h * math.pi * n / L * math.sin(a)
    e = 0.15 * L
    k = h / (L - e)
    a = max(0, min(t, L - t))
    if a < e:
        ang = math.pi * a / e
        v = k * (a - e / math.pi * math.sin(ang)) / 2
        m = k * (1 - math.cos(ang)) / 2
    else:
        v, m = k * (a - e / 2), k
    return (v if t <= L / 2 else h - v), m


def lines(L, p, step):
    import numpy as np

    low = []
    high = []
    for t in [-8, *np.linspace(0, L, int(L / step) + 1), L + 8]:
        v, m = curve(t, L, p)
        for r, seq in [(-10.3, low), (10.3, high)]:
            dz = r / math.hypot(m, 1)
            seq.append((float(t - L / 2 - m * dz), float(80 + v + dz)))
    return low, high


def flat_files(q):
    import ezdxf
    from ezdxf import zoom

    dest = ROOT / "DXF" / q["name"]
    dest.mkdir(parents=True, exist_ok=True)
    w, H, d, y0, rod = SIZES[q["name"]]
    L = q["travel"]

    def new():
        nonlocal doc, ms
        doc = ezdxf.new("R2010")
        doc.units = 4
        for a, b in [("OUTSIDE", 7), ("SLOT", 3), ("BORE", 5)]:
            doc.layers.add(a, color=b)
        ms = doc.modelspace()

    def rect(x, y, a, b, r):
        if r == 0:
            ms.add_lwpolyline(
                [(x, y), (x + a, y), (x + a, y + b), (x, y + b)],
                close=True,
                dxfattribs={"layer": "OUTSIDE"},
            )
            return
        v = math.tan(math.pi / 8)
        ms.add_lwpolyline(
            [
                (x + r, y, 0),
                (x + a - r, y, v),
                (x + a, y + r, 0),
                (x + a, y + b - r, v),
                (x + a - r, y + b, 0),
                (x + r, y + b, v),
                (x, y + b - r, 0),
                (x, y + r, v),
            ],
            format="xyb",
            close=True,
            dxfattribs={"layer": "OUTSIDE"},
        )

    def hole(x, y, r):
        ms.add_circle((x, y), r, dxfattribs={"layer": "BORE"})

    def finish(n):
        zoom.extents(ms, factor=1.05)
        doc.saveas(dest / (n + ".dxf"))

    doc = ms = None
    for p in q["paths"]:
        new()
        rect(0, 0, w - 10, H + 132, 7)
        for x in (9, w - 19):
            for z in [42, H + 90]:
                hole(x, z, 2.8)
        lo, hi = lines(L, p, 0.5)
        ms.add_lwpolyline(
            [
                (x + (w - 10) / 2, z - 14, int(j == len(seq) - 1))
                for seq in [lo, hi[::-1]]
                for j, (x, z) in enumerate(seq)
            ],
            format="xyb",
            close=True,
            dxfattribs={"layer": "SLOT"},
        )
        finish("Insert - " + label(p) + " - 12mm cut twice")
    B = q["deck"]
    inset = (B - w) / 2 + 14
    new()
    rect(0, 0, B, d, 28)
    for x in [inset, B - inset]:
        for y in [-57, 18]:
            hole(x, y - y0, 2.8)
    finish("Deck - 12mm")
    new()
    for y in (0, 142):
        rect(y, 0, 126, H + 132, 0)
        for z in [20, H + 112]:
            hole(y + 86, z, rod / 2)
    finish("End cheeks - 18mm pair")
    new()
    rect(0, 0, 150, 190, 42)
    finish("Pad - 10mm")
    for full in [True, False]:
        new()
        if full:
            rect(0, 0, 150, 190, 42)
        else:
            rect(0, 0, 62, 62, 10)
            hole(31, 31, 12.1)
        for x in [-22, 22]:
            for y in [-22, 22]:
                hole((75 if full else 31) + x, (95 if full else 31) + y, 2.25)
        finish("Pad carrier - 12mm" if full else "Upper socket - 14mm")
    new()
    rect(0, 0, 54, 116, 4)
    for x in [10, 44]:
        hole(x, 99, 7.53)
    hole(27, 39, 12.10)
    finish("Slider plan - 44mm")
    new()
    rect(0, 0, 49, 32, 5)
    hole(17, 16, rod / 2 + 3.03)
    finish("Lower block end - 54mm")
    new()
    rect(0, 0, 96, 32, 5)
    hole(64, 16, rod / 2 + 3.03)
    finish("Upper block end - 54mm")
    new()
    rect(0, 0, 54, 96, 0)
    hole(27, 22, 15.05)
    for x in [10, 44]:
        hole(x, 82, 5)
    finish("Upper block plan - secondary operation")

    new()
    rect(0, 0, w - 10, 150, 6)
    for x in (9, w - 19):
        for y in (39, 116):
            hole(x, y, 2.25)
    mid = (w - 10) / 2
    ms.add_lwpolyline(
        [
            (mid - L / 2, 42, 0),
            (mid + L / 2, 42, 1),
            (mid + L / 2, 70, 0),
            (mid - L / 2, 70, 1),
        ],
        format="xyb",
        close=True,
        dxfattribs={"layer": "SLOT"},
    )
    finish("Lid - 9mm")
    new()
    rect(0, 0, 38, 120, 8)
    hole(19, 22, 9.1)
    finish("Grip arm plan - 34mm")
