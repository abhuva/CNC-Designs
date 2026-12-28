"""Derive the curved Compact profiles from the 2021 machining drawings."""
import math
from pathlib import Path

import ezdxf
from ezdxf.math import Vec3


FILLET = 15  # mm, in the plane of the sheet
MAGNET = (20, 5, 10)  # parallel to edge, through pole axis, vertical
LONG_STATIONS = (150, 480, 810)  # from the engraved end
SHORT_STATIONS = (100, 300, 500)  # from the left edge
WALL = 3


def rounded_slot(sheet, x0, y0, x1, y1):
    r = 1.8  # leaves room for a 3.175 mm cutter
    for x in (x0, x1):
        sheet.add_line((x, y0 + r), (x, y1 - r))
    for y in (y0, y1):
        sheet.add_line((x0 + r, y), (x1 - r, y))
    for x, y, angle in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90),
                        (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
        sheet.add_arc((x, y), r, angle, angle + 90)


def magnet_slots(sheet):
    """Keep the same 3 mm wall and cutter clearance on all four edges."""
    length, depth, _ = MAGNET
    half = length / 2 + 2  # 1.8 mm corner plus 0.2 mm end clearance
    inside = WALL + depth + .4
    for x0, x1 in ((WALL, inside), (600 - inside, 600 - WALL)):
        for y in LONG_STATIONS:
            rounded_slot(sheet, x0, y - half, x1, y + half)
    for y0, y1 in ((WALL, inside), (960 - inside, 960 - WALL)):
        for x in SHORT_STATIONS:
            rounded_slot(sheet, x - half, y0, x + half, y1)


def transition(start, tip, pocket):
    """Trim the original cubic where a tangent circle also touches the pocket."""
    dx, dy, _ = tip - start
    centre, radius = pocket.dxf.center, pocket.dxf.radius
    # The fillet centre is one radius into the wood along the curve normal.
    # Bisect until its distance from the pocket centre equals the sum of radii.
    lo, hi = 0., 1.
    for _ in range(50):
        t = (lo + hi) / 2
        end = start + Vec3(dx * t**3, dy * t)
        normal = Vec3(-1, 3 * dx * t**2 / dy).normalize(FILLET)
        hub = end + normal if dx > 0 else end - normal
        if hub.distance(centre) > radius + FILLET:
            lo = t
        else:
            hi = t
    assert math.isclose(hub.distance(centre), radius + FILLET, abs_tol=1e-8)
    contact = centre + (hub - centre).normalize(radius)
    step = Vec3(0, dy * t / 3)
    return [start, start + step, start + 2 * step, end], hub, contact


def endpoint(point):
    return tuple(point.round(6))


def curved_sheet(original: Path, output: Path):
    # Keep DXF timestamps and file IDs stable on repeated builds.
    fixed = ezdxf.options.write_fixed_meta_data_for_testing
    try:
        ezdxf.options.write_fixed_meta_data_for_testing = True
        write_sheet(original, output)
    finally:
        ezdxf.options.write_fixed_meta_data_for_testing = fixed


def write_sheet(original, output):
    source = ezdxf.readfile(original)
    drawing = ezdxf.new("R2000", units=source.units)
    sheet = drawing.modelspace()
    seen = set()
    mouths = []
    # Index copies of the original arcs by both endpoints before trimming them.
    arcs = {}
    for entity in source.modelspace().query("ARC"):
        d = entity.dxf
        a, b = endpoint(entity.start_point), endpoint(entity.end_point)
        if a in arcs:  # Bottom repeats five pocket arcs.
            assert b in arcs and arcs[a][0] is arcs[b][0]
            continue
        arc = sheet.add_arc(d.center, d.radius, d.start_angle, d.end_angle)
        arcs[a], arcs[b] = (arc, "start_angle"), (arc, "end_angle")
    for entity in source.modelspace():
        d = entity.dxf
        kind = entity.dxftype()
        if kind == "LINE":
            a, b = d.start, d.end
            if 119 < abs(a.y - b.y) < 121:
                # The two sides of each lane were drawn in opposite directions.
                start, tip = sorted((a, b), key=lambda v: abs(v.y - 480))
                assert round(start.y, 6) in (230, 730)
                pocket, angle = arcs[endpoint(tip)]
                controls, hub, contact = transition(start, tip, pocket)
                pocket.dxf.set(angle, (contact - pocket.dxf.center).angle_deg)
                sheet.add_open_spline(controls, degree=3)
                a = (controls[-1] - hub).angle_deg
                b = (contact - hub).angle_deg
                if (b - a) % 360 > 180:
                    a, b = b, a
                sheet.add_arc(hub, FILLET, a, b)
                mouths.append((start, tip, contact))
            else:
                # The Bottom drawing repeats one outside edge.
                key = tuple(sorted((endpoint(a), endpoint(b))))
                if key not in seen:
                    sheet.add_line(a, b)
                    seen.add(key)
        elif kind == "CIRCLE":
            sheet.add_circle(d.center, d.radius)
        elif kind != "ARC":
            raise ValueError(f"Unexpected {kind} in {original.name}")
    assert len(mouths) == 20 and len(sheet) == 72
    if output.stem == "Middle":
        magnet_slots(sheet)
    output.parent.mkdir(exist_ok=True)
    drawing.saveas(output)
    check = ezdxf.readfile(output)
    assert check.units == 4 and not check.audit().errors
    curves = check.modelspace().query("SPLINE")
    arcs = check.modelspace().query("ARC")
    rounds = [arc for arc in arcs if arc.dxf.radius == FILLET]
    seats = {endpoint(point): arc for arc in arcs if arc.dxf.radius > FILLET
             for point in (arc.start_point, arc.end_point)}
    assert len(curves) == len(rounds) == len(mouths)
    for curve, arc, (start, _, contact) in zip(curves, rounds, mouths):
        points = Vec3.list(curve.control_points)
        assert points[0].isclose(start)
        assert points[0].x == points[1].x == points[2].x
        assert {endpoint(arc.start_point), endpoint(arc.end_point)} == {endpoint(points[-1]), endpoint(contact)}
        assert abs((points[-1] - points[-2]).dot(points[-1] - arc.dxf.center)) < 1e-7
        seat = seats[endpoint(contact)]
        assert math.isclose(arc.dxf.center.distance(seat.dxf.center), FILLET + seat.dxf.radius)
        assert 0 < (arc.dxf.end_angle - arc.dxf.start_angle) % 360 < 90
    if output.stem == "Top":
        comparison(output.with_name("Lane.svg"), curves[0].control_points, *mouths[0][1:])


def comparison(file, controls, tip, contact):
    """Show the top opening at true proportions, with the old taper overlaid."""
    # Mirror one edge around the 80 mm pocket, centred at the origin.
    (x, y), (a, _), (b, _), (u, v), (i, j), (p, q) = [
        (round(400 - abs(along - 480), 4), round(40 - abs(across - controls[0][0]), 4))
        for across, along, _ in [*controls, tip, contact]
    ]
    assert (x, y, j) == (150, 40, 26)
    file.write_text(f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="-55 -59 267 118">
  <title>Top sheet · Original taper and rounded pocket entrance</title>
  <rect x="-55" y="-59" width="267" height="118" fill="#eddbbf"/>
  <path d="M215 -{y} H{x} C{a} -{y} {b} -{y} {u} -{v}
           A{FILLET} {FILLET} 0 0 1 {p} -{q} A40 40 0 1 0 {p} {q}
           A{FILLET} {FILLET} 0 0 1 {u} {v} C{b} {y} {a} {y} {x} {y} H215"
        fill="#fffcf6" stroke="#170950" stroke-width="1.25" stroke-linejoin="round"/>
  <path d="M{x} -{y} L{i} -{j} A40 40 0 0 0 {p} -{q}
           M{x} {y} L{i} {j} A40 40 0 0 1 {p} {q}"
        fill="none" stroke="#c45411" stroke-dasharray="4 2" stroke-width="1.15"/>
</svg>
""", encoding="utf-8", newline="\n")
