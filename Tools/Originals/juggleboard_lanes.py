"""Derive the curved Compact and Modular profiles from the 2021 drawings."""
import math
import sys
from pathlib import Path

import ezdxf
from ezdxf.math import Matrix44, Vec3
from ezdxf.upright import upright_all
from jinja2 import Environment, StrictUndefined


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "DXF"))
import magnet_joint
from round_tabs import FACE_TRIM, SOCKET_PLAY, STATIONS, TAB_RADIUS, edge_joint, skim_bounds

FILLET = 15  # mm, in the plane of the sheet
LOWER_LANE_WIDTH = 64  # Same cut through the middle and bottom sheets.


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


def lower_rail_point(point):
    """Move a point on the parallel run out from its lane centre."""
    centre = 60 + 120 * round((point.x - 60) / 120)
    assert math.isclose(abs(point.x - centre), 30)
    return Vec3(centre + math.copysign(LOWER_LANE_WIDTH / 2, point.x - centre), point.y)


def lower_rail_curve(controls):
    """Widen the start of the cubic without moving the R15 fillet at its end."""
    start, _, handle, end = controls
    wide = lower_rail_point(start)
    # Extend the last handle along the existing tangent back to the new rail.
    # The first three points stay collinear for zero curvature at the straight.
    handle = end + (handle - end) * ((wide.x - end.x) / (handle.x - end.x))
    handle = Vec3(wide.x, handle.y)
    return [wide, wide.lerp(handle), handle, end]


def curved_sheet(original: Path, output: Path, *, track=False, magnets=True, cord=False):
    # Keep DXF timestamps and file IDs stable on repeated builds.
    fixed = ezdxf.options.write_fixed_meta_data_for_testing
    try:
        ezdxf.options.write_fixed_meta_data_for_testing = True
        write_sheet(original, output, track, magnets, cord)
    finally:
        ezdxf.options.write_fixed_meta_data_for_testing = fixed


def single_track(source):
    """Keep the first Modular lane and its dowels. Replace the nested stock outline."""
    sheet = ezdxf.new("R2000").modelspace()
    # The first Top and Bottom lanes sit 1 mm apart in their respective layouts.
    origin = min(e.dxf.center.x for e in source.query("ARC") if e.dxf.radius >= 35)
    dx = 60 - origin
    for e in source:
        d = e.dxf
        if e.dxftype() == 'LINE':
            if all(abs(p.x - origin) <= 41 and 100 < p.y < 860 for p in (d.start, d.end)):
                sheet.add_line(d.start + Vec3(dx, 0), d.end + Vec3(dx, 0))
        elif e.dxftype() in ('ARC', 'CIRCLE') and abs(d.center.x - origin) < 34 and 0 < d.center.y < 960:
            c = d.center + Vec3(dx, 0)
            if e.dxftype() == 'CIRCLE':
                sheet.add_circle(c, d.radius)
            elif d.radius >= 35:
                sheet.add_arc(c, d.radius, d.start_angle, d.end_angle)
    # Remove the old 2 mm gap while keeping the 120 mm lane pitch and R20 corners.
    for x in (0, 120):
        sheet.add_line((x, 20), (x, 940))
    for y in (0, 960):
        sheet.add_line((20, y), (100, y))
    for x, y, angle in ((100, 940, 0), (20, 940, 90), (20, 20, 180), (100, 20, 270)):
        sheet.add_arc((x, y), 20, angle, angle + 90)
    return sheet


def flip_sheet(sheet, width):
    """Keep the engraved end at Y=0 and emit ordinary XY arcs for CAM."""
    flip = Matrix44.scale(-1,1,1) @ Matrix44.translate(width,0,0)
    for entity in sheet:
        entity.transform(flip)
    upright_all(sheet)


def long_edges(sheet, width, play=SOCKET_PLAY):
    edges = [e for e in sheet.query("LINE") if abs(e.dxf.start.y-e.dxf.end.y) > 850]
    assert len(edges) == 2
    for e in edges:
        x = round(e.dxf.start.x)
        assert x in (0,width) and math.isclose(x,e.dxf.end.x,abs_tol=1e-6)
        socket = x == width
        start,end = sorted((round(e.dxf.start.y),round(e.dxf.end.y)))
        points = [(x,start if socket else end,0)]
        for station in (STATIONS if socket else reversed(STATIONS)):
            points.extend(edge_joint(station, socket=socket, width=width, play=play))
        points.append((x,end if socket else start,0))
        sheet.delete_entity(e)
        sheet.add_lwpolyline(points, format="xyb")


def tab_skim(output):
    """Machine from the upper face of the Middle, before profiling the tabs."""
    layer = f"Skim_{FACE_TRIM:g}mm"
    doc = ezdxf.new("R2000", units=4)
    doc.layers.add(layer)
    for station in STATIONS:
        x,y,w,h = skim_bounds(station)
        doc.modelspace().add_lwpolyline([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],
                                        close=True, dxfattribs={"layer":layer})
    doc.saveas(output)
    check = ezdxf.readfile(output)
    assert check.units == 4 and not check.audit().errors
    assert len(check.modelspace()) == len(STATIONS)


def write_sheet(original, output, track, magnets, cord=False):
    lower = output.stem in ("Middle", "Bottom", "Plain-Lower")
    source = ezdxf.readfile(original)
    layout = single_track(source.modelspace()) if track else source.modelspace()
    drawing = ezdxf.new("R2000", units=source.units)
    sheet = drawing.modelspace()
    seen = set()
    mouths = []
    # Index copies of the original arcs by both endpoints before trimming them.
    arcs = {}
    for entity in layout.query("ARC"):
        d = entity.dxf
        a, b = endpoint(entity.start_point), endpoint(entity.end_point)
        if a in arcs:  # Bottom repeats five pocket arcs.
            assert b in arcs and arcs[a][0] is arcs[b][0]
            continue
        arc = sheet.add_arc(d.center, d.radius, d.start_angle, d.end_angle)
        arcs[a], arcs[b] = (arc, "start_angle"), (arc, "end_angle")
    for entity in layout:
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
                if lower:
                    controls = lower_rail_curve(controls)
                pocket.dxf.set(angle, (contact - pocket.dxf.center).angle_deg)
                sheet.add_open_spline(controls, degree=3)
                a = (controls[-1] - hub).angle_deg
                b = (contact - hub).angle_deg
                if (b - a) % 360 > 180:
                    a, b = b, a
                sheet.add_arc(hub, FILLET, a, b)
                mouths.append((start, tip, contact))
            else:
                if lower and math.isclose(abs(a.y - b.y), 500):
                    a, b = lower_rail_point(a), lower_rail_point(b)
                # The Bottom drawing repeats one outside edge.
                key = tuple(sorted((endpoint(a), endpoint(b))))
                if key not in seen:
                    sheet.add_line(a, b)
                    seen.add(key)
        elif kind == "CIRCLE":
            sheet.add_circle(d.center, d.radius)
        elif kind != "ARC":
            raise ValueError(f"Unexpected {kind} in {original.name}")
    assert len(mouths) == (4 if track else 20)
    assert len(sheet) == (24 if track else 72)
    output.parent.mkdir(exist_ok=True)
    if (magnets or cord) and output.stem in ("Middle","Bottom"):
        import cord_joint
        long_edges(sheet, 120 if track else 600, cord_joint.SOCKET_PLAY if cord else SOCKET_PLAY)
        if output.stem == "Middle":
            tab_skim(output.with_name("Middle-Tab-Skim-0.5mm.dxf"))
    if magnets and output.stem == "Middle":
        for loop in magnet_joint.magnet_slots(120 if track else 600):
            sheet.add_lwpolyline(loop, format="xyb", close=True)
    if output.stem == "Bottom":
        # Cut from below, with the engraved end still at Y=0. Mirror every
        # entity, including the original lane splines and arc orientations.
        flip_sheet(sheet, 120 if track else 600)
    drawing.saveas(output)
    check = ezdxf.readfile(output)
    assert check.units == 4 and not check.audit().errors
    if output.stem == "Bottom":
        flip_sheet(check.modelspace(), 120 if track else 600)
    curves = check.modelspace().query("SPLINE")
    arcs = check.modelspace().query("ARC")
    rounds = [arc for arc in arcs if arc.dxf.radius == FILLET]
    seats = {endpoint(point): arc for arc in arcs if arc.dxf.radius > FILLET
             for point in (arc.start_point, arc.end_point)}
    assert len(curves) == len(rounds) == len(mouths)
    for curve, arc, (start, _, contact) in zip(curves, rounds, mouths):
        points = Vec3.list(curve.control_points)
        assert points[0].isclose(lower_rail_point(start) if lower else start)
        assert points[0].x == points[1].x == points[2].x
        assert {endpoint(arc.start_point), endpoint(arc.end_point)} == {endpoint(points[-1]), endpoint(contact)}
        assert abs((points[-1] - points[-2]).dot(points[-1] - arc.dxf.center)) < 1e-7
        seat = seats[endpoint(contact)]
        assert math.isclose(arc.dxf.center.distance(seat.dxf.center), FILLET + seat.dxf.radius)
        assert 0 < (arc.dxf.end_angle - arc.dxf.start_angle) % 360 < 90
    if output.stem == "Top":
        comparison(output.with_name("Lane.svg"), curves[0].control_points, *mouths[0][1:])


def joint_section(folder, thickness, roundover):
    """Use the cutting arcs for the view down onto the middle sheets."""
    # Plan view of one opposing pair, using the same arcs as the middle DXF.
    points = magnet_joint.pocket()
    path = [f"M{points[0][0]:g} {points[0][1]:g}"]
    for (x,y,b), (u,v,_) in zip(points, points[1:] + points[:1]):
        if b:
            r = math.hypot(u-x,v-y) * (1+b*b) / (4*abs(b))
            path.append(f"A{r:g} {r:g} 0 0 {int(b>0)} {u:g} {v:g}")
        else:
            path.append(f"L{u:g} {v:g}")
    template = Environment(undefined=StrictUndefined, keep_trailing_newline=True).from_string(
        Path(__file__).with_name("magnet-joint.svg").read_text(encoding="utf-8"))
    drawing = template.render(pocket=" ".join(path), hardware=magnet_joint.HARDWARE,
                              gap=round(2*(magnet_joint.WALL + magnet_joint.FRONT_GAP), 3))
    (folder/"Joint.svg").write_text(drawing, encoding="utf-8", newline="\n")

    def outline(socket):
        points = edge_joint(0, socket=socket, width=0)
        commands = [f"L0 {points[0][1]:.5f}"]
        for (x,y,b), (u,v,_) in zip(points, points[1:]):
            radius = math.hypot(u-x,v-y) * (1+b*b) / (4*abs(b))
            commands.append(f"A{radius:g} {radius:g} 0 0 {int(b>0)} {u:.5f} {v:.5f}")
        return " ".join(commands)
    template = Environment(undefined=StrictUndefined, keep_trailing_newline=True).from_string(
        Path(__file__).with_name("round-joint.svg").read_text(encoding="utf-8"))
    drawing = template.render(left=outline(True), right=outline(False), radius=TAB_RADIUS,
                              depth=TAB_RADIUS+SOCKET_PLAY, trim=FACE_TRIM, t=thickness, r=roundover)
    (folder/"Long-edge.svg").write_text(drawing, encoding="utf-8", newline="\n")


def lane_sections(folder, radius, thickness, roundover, straight, pocket, top_gap, *, magnetic):
    """Draw the nominal transverse sections at the two resting heights."""
    template = Environment(undefined=StrictUndefined, keep_trailing_newline=True,
                           trim_blocks=True, lstrip_blocks=True).from_string(
        Path(__file__).with_name("lane-section.svg").read_text(encoding="utf-8"))
    if magnetic:
        joint_section(folder, thickness, roundover)
    cx, cy = top_gap + roundover, thickness - roundover
    for name, title, half in (("Straight", "On the straight", straight), ("Pocket", "In the pocket", pocket)):
        # Origin at the centre of the opening, level with the middle sheet's top face.
        height = math.sqrt(radius**2 - half**2)
        # The shortest gap lies on the line joining the two circle centres.
        assert height > cy
        distance = math.hypot(cx, height - cy)
        gap = distance - radius - roundover
        assert gap > 0
        dx, dy = cx / distance, (height - cy) / distance
        svg = template.render(
            title=title, r=radius, t=thickness, rounding=roundover, cx=cx, cy=cy, half=half, top=top_gap,
            h=height, clearance=2*thickness + height - radius, gap=gap,
            near_x=radius * dx, near_y=height - radius * dy,
            rail_x=cx - roundover * dx, rail_y=cy + roundover * dy)
        (folder / f"{name}.svg").write_text(svg, encoding="utf-8", newline="\n")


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
