"""Generate the assemblies, viewer meshes and nominal DXFs. See README for scope."""

import json

import cadquery as cq
from profiles import PALETTE, ROOT, SIZES, curve, flat_files, label, lines, specs

V = cq.Vector


def block(x, y, z, w, d, h, r=0, axis="Z"):
    b = cq.Workplane("XY").box(w, d, h)
    if r:
        b = b.edges("|" + axis).fillet(r)
    return b.val().translate((x, y, z))


def cyl(x, y, z, r, h, axis="z", bore=0):
    v = V(*{"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis])
    o = V(x, y, z) - v * h / 2
    c = cq.Solid.makeCylinder(r, h, o, v)
    return c.cut(cq.Solid.makeCylinder(bore, h, o, v)) if bore else c


def panel(q, p):
    w, H, L = q["width"], q["rise"], q["travel"]
    a = block(0, 50, 80 + H / 2, w - 10, 12, H + 132, 7, "Y")
    for s in [-1, 1]:
        for z in [56, H + 104]:
            a = a.cut(cyl(s * (w / 2 - 14), 50, z, 2.8, 14, "y"))
    lo, hi = lines(L, p, 2)

    def pt(xz):
        return V(xz[0], 43, xz[1])

    def edge(path):
        pts = list(map(pt, path))
        if p[0] == 0:
            return [cq.Edge.makeLine(pts[0], pts[-1])]
        tangent = V(1 if path[0][0] < path[-1][0] else -1, 0, 0)
        return [
            cq.Edge.makeLine(pts[0], pts[1]),
            cq.Edge.makeSpline(pts[1:-1], tangents=(tangent, tangent)),
            cq.Edge.makeLine(pts[-2], pts[-1]),
        ]

    rim = edge(lo) + [
        cq.Edge.makeThreePointArc(
            pt(lo[-1]), pt((L / 2 + 18.3, lo[-1][1] + 10.3)), pt(hi[-1])
        )
    ]
    rim += edge(hi[::-1]) + [
        cq.Edge.makeThreePointArc(
            pt(hi[0]), pt((-L / 2 - 18.3, lo[0][1] + 10.3)), pt(lo[0])
        )
    ]
    return a.cut(cq.Solid.extrudeLinear(cq.Wire.assembleEdges(rim), [], V(0, 14, 0)))


def make(name):
    q = specs(name)
    flat_files(q)
    w, H, d, y0, rod = SIZES[name]
    L = w - 112
    R = rod / 2
    S = w / 2 - 14
    B = q["deck"]
    meshes = {}
    parts = []
    assembly = cq.Assembly(name=name)
    # Each example is part-way through an independent rising stroke.
    idx = 6 if name == "Compact" else 2
    t = round(L * (0.48 if name == "Compact" else 0.63), 1)
    lift = curve(t, L, q["paths"][idx])[0]

    def add(k, b, c, g="base", show=True):
        assert b.isValid() and b.Volume() > 0, k
        vs, fs = b.tessellate(0.035, 0.18)
        meshes[k] = [[[round(t, 5) for t in p.toTuple()] for p in vs], fs]
        if g != "panel":
            parts.append([k, c, g])
        if not show:
            return
        x = t - L / 2 if g in ["truck", "head", "wheel", "grip"] else 0
        z = lift if g in ["head", "wheel", "grip"] else 0
        rgb = PALETTE[("teal" if name == "Compact" else "red") if c == "accent" else c]
        assembly.add(
            b,
            name=k,
            color=cq.Color(*[(rgb >> n & 255) / 255 for n in (16, 8, 0)]),
            loc=cq.Location(V(x, 0, z)),
        )

    mat = block(0, y0 + d / 2, 1, B - 8, d - 8, 2, 24)
    add("Grip mat", mat, "ink")
    deck = block(0, y0 + d / 2, 8, B, d, 12, 28)
    lid = block(0, -19, H + 150.5, w - 10, 150, 9, 6)
    cut = (
        cq.Workplane("XY")
        .slot2D(L + 28, 28)
        .extrude(12)
        .val()
        .translate((0, -38, H + 145))
    )
    lid = lid.cut(cut)
    for s, tag in [(-1, "L"), (1, "R")]:
        x = s * S
        side = block(x, -19, 80 + H / 2, 18, 126, H + 132)
        for y in [-57, 18]:
            deck = deck.cut(cyl(x, y, 8, 2.8, 14))
            side = side.cut(cyl(x, y, 24, 2.2, 22))
            add(tag + " deck screw " + str(y), cyl(x, y, 18, 2.1, 32), "steel")
        for z in [34, H + 126]:
            side = side.cut(cyl(x, 4, z, R, 20, "x"))
            add(
                tag + " stop " + str(z),
                cyl(s * (S - 12), 4, z, R + 4, 6, "x", R + 0.1),
                "ink",
            )
        for y in [-55, 22]:
            lid = lid.cut(cyl(x, y, H + 150.5, 2.25, 12))
            side = side.cut(cyl(x, y, H + 138, 2.1, 18))
            add(tag + " lid screw " + str(y), cyl(x, y, H + 142, 2, 26), "brass", "lid")
        for z in [56, H + 104]:
            for direction, labelside in [(1, "Rear"), (-1, "Front")]:

                def yy(a, direction=direction):
                    return -19 + direction * (a + 19)

                suffix = labelside + " " + tag + " " + str(z)
                side = side.cut(cyl(x, yy(37), z, 3.8, 16, "y"))
                add("Insert " + suffix, cyl(x, yy(37), z, 3.7, 14, "y", 2.52), "brass")
                group = "rearFix" if direction == 1 else "frontFix"
                add("Bolt " + suffix, cyl(x, yy(44), z, 2.5, 26, "y"), "steel", group)
                add(
                    "Washer " + suffix,
                    cyl(x, yy(56.5), z, 8, 1, "y", 2.6),
                    "ink",
                    group,
                )
                add(
                    "Thumb nut " + suffix, cyl(x, yy(62), z, 8, 10, "y"), "brass", group
                )
                add(
                    "Thumb mark " + suffix,
                    cyl(x, yy(67.5), z, 5, 1, "y"),
                    "accent",
                    group,
                )
        add("End " + tag, side, "maple")
    add("Lid", lid, "maple", "lid")
    add("Deck", deck, "maple")
    for z in [34, H + 126]:
        suffix = str(z)
        add("Rail " + suffix, cyl(0, 4, z, R, w - 10, "x"), "steel")
        upper = z != 34
        bar = block(
            0, -12 if upper else 11.5, z, 54, 96 if upper else 49, 32, 5, "X"
        ).cut(cyl(0, 4, z, R + 3.03, 56, "x"))
        if upper:
            bar = bar.cut(cyl(0, -38, z, 15.05, 34))
            add("Riser sleeve", cyl(0, -38, z, 15, 32, "z", 12.3), "brass", "truck")
        for x in [-17, 17]:
            bar = bar.cut(cyl(x, 22, z, 5, 34))
        add("Rail block " + suffix, bar, "ink", "truck")
        add("Bush " + suffix, cyl(0, 4, z, R + 3, 54, "x", R + 0.07), "brass", "truck")
        add(
            "Accent " + suffix,
            block(0, -60.35 if upper else -13.35, z, 26, 0.7, 4, 1.8, "Y"),
            "accent",
            "truck",
        )
    slider = block(0, -19, 80, 54, 116, 44, 4).cut(cyl(0, -38, 80, 12.1, 46))
    for x in [-17, 17]:
        add("Post " + str(x), cyl(x, 22, 80 + H / 2, 5, H + 124), "steel", "truck")
        slider = slider.cut(cyl(x, 22, 80, 7.53, 46))
        add("Guide " + str(x), cyl(x, 22, 80, 7.5, 44, "z", 5.06), "brass", "head")
    # The tube moves with the original twin-post slider. A loose upper
    # sleeve limits lateral excursion. The lower guides prevent yaw.
    slider = slider.cut(cyl(0, 28, 80, 5.05, 24, "y"))
    tube = cyl(0, -38, 58 + (H + 125) / 2, 12, H + 125, "z", 10)
    carrier = block(0, -38, H + 189, 150, 190, 12, 42)
    socket = block(0, -38, H + 176, 62, 62, 14, 10).cut(cyl(0, -38, H + 176, 12.1, 16))
    for z, b in [(80, 54), (H + 176, 62)]:
        bore = cyl(0, -38, z, 2.1, b + 2, "x")
        tube = tube.cut(bore)
        if z == 80:
            slider = slider.cut(bore)
        else:
            socket = socket.cut(bore)
        add("Cross pin " + str(z), cyl(0, -38, z, 2, b, "x"), "brass", "head")
    for x in [-22, 22]:
        for y in [-60, -16]:
            bore = cyl(x, y, H + 182, 2.25, 28)
            socket = socket.cut(bore)
            carrier = carrier.cut(bore)
            add(f"Pad bolt {x} {y}", cyl(x, y, H + 182, 2, 26), "steel", "head")
    # Axle is fixed to the slider and the handle. Only the two wheels rotate.
    slider = slider.cut(cyl(0, -66, 80, 5.05, 24, "y")).cut(
        cyl(0, -66, 80, 1.55, 56, "x")
    )
    spindle = cyl(0, -107.5, 80, 5, 105, "y")
    arm = block(0, -170, 80, 38, 120, 34, 8)
    arm = arm.cut(cyl(0, -135, 80, 5.05, 52, "y")).cut(cyl(0, -208, 80, 9.1, 36))
    for y, wid in [(-66, 54), (-134, 38)]:
        drill = cyl(0, y, 80, 1.55, wid + 2, "x")
        spindle = spindle.cut(drill)
        if y == -134:
            arm = arm.cut(drill)
        add(
            "Key " + str(y),
            cyl(0, y, 80, 1.5, wid, "x"),
            "brass",
            "head" if y == -66 else "grip",
        )
    add("Front axle", spindle, "steel", "head")
    add("Front spacer", cyl(0, -80, 80, 7, 6, "y", 5.1), "brass", "head")
    add("Front roller", cyl(0, -88, 80, 10, 10, "y", 5.08), "ink", "wheel")
    add("Outer spacer", cyl(0, -101.5, 80, 7, 17, "y", 5.1), "brass", "head")
    add("Arm", arm, "walnut", "grip")
    add("Grip tenon", cyl(0, -208, 80, 9, 34), "maple", "grip")
    grip = (
        cq.Workplane("XY")
        .circle(16)
        .extrude(134)
        .edges()
        .fillet(5)
        .val()
        .translate((0, -208, 97))
    )
    add("Handle", grip, "accent", "grip")
    add("Slider", slider, "maple", "head")
    add("Riser tube", tube, "steel", "head")
    add("Socket", socket, "ink", "head")
    add("Palm carrier", carrier, "walnut", "head")
    pad = block(0, -38, H + 200, 150, 190, 10, 42)
    mark = block(0, -111, H + 204.7, 38, 4, 0.6, 1.8)
    add("Palm pad", pad.cut(mark), "accent", "head")
    add("Inlay", mark, "ivory", "head")
    add("Axle", cyl(0, 36, 80, 5, 38, "y"), "steel", "head")
    add("Spacer", cyl(0, 42, 80, 7, 6, "y", 5.08), "brass", "head")
    add("Roller", cyl(0, 50, 80, 10, 10, "y", 5.08), "ink", "wheel")
    add("Cap", cyl(0, 55.4, 80, 6, 0.8, "y"), "accent", "head")
    add("Dot", cyl(0, 55.5, 88, 1, 0.6, "y"), "ivory", "wheel")
    for j, p in enumerate(q["paths"]):
        wall = panel(q, p)
        add(label(p), wall, "light", "panel", j == idx)
        if j == idx:
            assembly.add(
                wall.translate((0, -138, 0)),
                name="Front " + label(p),
                color=cq.Color(1, 0.86, 0.61),
            )
    assembly.export(str(ROOT / (name + ".step")))
    q.update(
        meshes=meshes,
        parts=parts,
        names=[label(p) for p in q["paths"]],
        demo=[idx, t, lift],
    )
    (ROOT / "source" / (name + ".json")).write_text(
        json.dumps(q, separators=(",", ":"))
    )
    print(name, len(assembly.children), "solids", flush=True)


if __name__ == "__main__":
    for name in SIZES:
        make(name)
