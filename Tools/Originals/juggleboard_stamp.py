"""Recess the EigenArts signature or standalone E. Keep the old figure for Tracks v1."""
import math
from contextlib import contextmanager
from pathlib import Path

import ezdxf
from ezdxf.math import Bezier4P, Vec2
import numpy as np
import shapely as sh
import trimesh as tr


BRANDING = Path(__file__).resolve().parents[2] / "Branding"


def lettering(artwork, centre, height, *, underside=False, fill=None):
    """Scale outlined lettering uniformly and preserve the islands inside letters."""
    import svgelements as svg

    strokes = []
    selected = []
    for shape in svg.SVG.parse(str(artwork)).elements():
        if not isinstance(shape, svg.Shape):
            continue
        path = svg.Path(shape)
        path.reify()  # Apply the SVG transforms before sampling each curve.
        ink = sh.Polygon()
        for segment in path:
            if isinstance(segment, svg.Move):
                points = [tuple(segment.end)]
            elif isinstance(segment, svg.Close):
                ink = ink.symmetric_difference(sh.Polygon(points))
            else:
                count = 1 if isinstance(segment, svg.Line) else 48
                points.extend(segment.npoint(np.linspace(0, 1, count + 1)[1:]))
        strokes.append(ink)
        if fill and shape.fill.hex.lower() == fill.lower():
            selected.append(ink)
    mark = sh.union_all(strokes)
    x0, y0, x1, y1 = mark.bounds
    scale = height / (y1 - y0)
    origin = ((x0 + x1) / 2, (y0 + y1) / 2)
    if fill:
        # Keep each ink registered to the bounds of the complete signature.
        assert selected, fill
        mark = sh.union_all(selected)
    if underside:
        # Flip the board about its length. SVG right and down become +X and +Y.
        mark = sh.transform(mark, lambda xy: centre + (xy - origin) * scale)
    else:
        # At the front, the reader looks along +X with -Y to their right.
        mark = sh.transform(mark, lambda xy: centre - (xy - origin)[:, ::-1] * scale)
    mark = mark.simplify(.01)
    assert mark.is_valid
    return mark


def signature(centre, height, *, initial=False):
    artwork = BRANDING / ("EigenArts-mark.svg" if initial else "EigenArts.svg")
    mark = lettering(artwork, centre, height)
    assert mark.is_valid and sum(len(s.interiors) for s in mark.geoms) == (0 if initial else 3)
    return mark


@contextmanager
def detail_drawing(output, layer):
    fixed = ezdxf.options.write_fixed_meta_data_for_testing
    try:
        ezdxf.options.write_fixed_meta_data_for_testing = True
        drawing = ezdxf.new("R2000", units=ezdxf.units.MM)
        drawing.layers.add(layer)
        yield drawing.modelspace()
        drawing.saveas(output)
    finally:
        ezdxf.options.write_fixed_meta_data_for_testing = fixed


def engraving(mark, output, *, half_width, underside=False):
    """Export from the cutter's point of view with the branded end at Y=0."""
    layer = "ENGRAVE_2MM" if underside else "ENGRAVE_3MM"
    across = 1 if underside else -1
    with detail_drawing(output, layer) as sheet:
        for stroke in mark.geoms:
            for ring in (stroke.exterior, *stroke.interiors):
                outline = [(half_width + across * y, 480 + x) for x, y in list(ring.coords)[:-1]]
                sheet.add_lwpolyline(outline, close=True, dxfattribs={"layer": layer})
    check = ezdxf.readfile(output)
    assert check.units == 4 and not check.audit().errors
    paths = list(check.modelspace())
    assert paths and all(p.closed and p.dxf.layer == layer for p in paths)
    restored = sh.Polygon()
    for path in paths:
        loop = sh.Polygon([(y - 480, across * (x - half_width)) for x, y in path.get_points('xy')])
        assert loop.is_valid
        restored = restored.symmetric_difference(loop)
    assert restored.symmetric_difference(mark).area < 1e-6


def foot_recesses(output, half_width, inset):
    """Cut from the underside. Keep true circles in the drawing and mesh them for display."""
    layer = "POCKET_2MM"
    stations = np.linspace(40, 920, 4)
    locations = [(x, y) for x in (inset, 2 * half_width - inset) for y in stations]
    if half_width == 300:
        # The centre pocket begins 45 mm from the end. Move these feet outwards.
        locations.extend([(half_width, 24), (half_width, 936)])
    with detail_drawing(output, layer) as sheet:
        for centre in locations:
            sheet.add_circle(centre, 8.2, dxfattribs={"layer": layer})
    check = ezdxf.readfile(output)
    assert check.units == 4 and not check.audit().errors
    circles = list(check.modelspace())
    assert len(circles) == len(locations)
    assert all(c.dxftype() == 'CIRCLE' and c.dxf.layer == layer and c.dxf.radius == 8.2 for c in circles)
    centres = sorted((c.dxf.center.x, c.dxf.center.y) for c in circles)
    assert np.allclose(centres, sorted(locations))
    return sh.MultiPolygon([sh.Point(y - 480, x - half_width).buffer(8.2, quad_segs=32) for x, y in centres])


def engraved_base(profile, thickness, output, *, track, magnetic, logo=True):
    """Leave the lettering centred between the two inner pairs of feet."""
    from juggleboard_lanes import LOWER_LANE_WIDTH

    half_width = 60 if track else 300
    inset = (120 - LOWER_LANE_WIDTH) / 4
    rail = half_width - inset
    details = []
    if track and logo:
        artwork = lettering(BRANDING / 'EigenArts.svg', (0, -rail), 2 * inset - 7, underside=True)
        details.append((artwork, -rail, 3, 'EigenArts'))
    if magnetic and track:
        label = lettering(Path(__file__).with_name('Tracks-label.svg'), (0, rail), 18, underside=True)
        assert len(label.geoms) == len('MagnetsV2.0')
        details.append((label, rail, 4, 'Magnets-V2.0'))
    elif magnetic:
        label = lettering(Path(__file__).with_name('Juggleboard-label.svg'), (0, rail), 21, underside=True)
        assert len(label.geoms) == len('magneticv2.0') + 1  # separate dot over the i
        details = [(label, rail, 4, 'magnetic-v2.0')]
    for mark, y, holes, name in details:
        assert sum(len(s.interiors) for s in mark.geoms) == holes
        x0, y0, x1, y1 = mark.bounds
        assert abs(x0 + x1) < .02 and abs(y0 + y1 - 2*y) < .02
        assert profile.contains(mark) and profile.boundary.distance(mark) >= 3.49
        engraving(mark, output / f'Underside-{name}-2mm.dxf', half_width=half_width, underside=True)
    feet = foot_recesses(output / 'Underside-Feet-2mm.dxf', half_width, inset)
    marks = sh.union_all([mark for mark,*_ in details])
    assert feet.is_valid and profile.contains(feet) and profile.boundary.distance(feet) > 5
    assert marks.is_empty or marks.distance(feet) > 30
    # Reverse only Z so the upper face stays flush against the middle sheet.
    base = engraved_top(profile, thickness, marks.union(feet), depth=2)
    base.apply_transform(tr.transformations.reflection_matrix([0, 0, thickness/2], [0, 0, 1]))
    assert base.is_volume
    return base


def figure(centre, height):
    # Cubic outlines traced from the original EigenArts-Halle artwork. The
    # figure measures 624 units high and the artwork's Y axis points down.
    def outline(start, *curves):
        points = [Vec2(start)]
        for curve in curves:
            segment = Bezier4P([points[-1], *Vec2.list(curve)])
            points.extend(Vec2.list(segment.flattening(.25))[1:])
        return sh.Polygon([(v.x, v.y) for v in points])

    sweep = outline((110, 529),
        ((74, 477), (57, 410), (57, 348)),
        ((57, 166), (205, 17), (388, 17)),
        ((453, 17), (518, 36), (567, 70)),
        ((525, 51), (478, 41), (426, 41)),
        ((236, 41), (81, 195), (81, 386)),
        ((81, 439), (91, 487), (110, 529)))
    body = outline((432, 102),
        ((297, 125), (198, 244), (198, 375)),
        ((198, 494), (270, 594), (379, 638)),
        ((396, 645), (396, 637), (386, 622)),
        ((356, 593), (345, 577), (339, 536)),
        ((278, 491), (243, 425), (243, 346)),
        ((243, 230), (324, 127), (432, 102)))
    head = outline((365, 238),
        ((405, 238), (418, 287), (388, 325)),
        ((371, 346), (343, 358), (322, 347)),
        ((294, 333), (294, 295), (316, 265)),
        ((329, 248), (347, 238), (365, 238)))
    arm = outline((374, 420),
        ((395, 370), (433, 344), (489, 341)),
        ((558, 341), (609, 285), (611, 215)),
        ((624, 302), (560, 374), (479, 376)),
        ((430, 376), (396, 394), (374, 420)))
    mark = sh.MultiPolygon([sweep, body, head, arm])
    assert mark.is_valid
    factor = height / 624
    return sh.transform(mark, lambda xy: (xy - (335, 329)) * (factor, -factor) + centre)


def rounded_rim(profile, thickness, radius):
    """Sweep a quarter circle along each rail and the perimeter, leaving dowels flush."""
    profile = sh.orient_polygons(profile)
    # Sixteen chords keep the radial error under 0.008 mm at R6. Avoid a
    # vertex row at the 3 mm engraving depth used by the viewer's ink mask.
    angles = np.linspace(0, math.pi / 2, 17)
    offsets = radius * (1 - np.cos(angles))
    heights = thickness - radius + radius * np.sin(angles)
    assert not np.any(np.round(heights, 4) == thickness - 3)
    rings, strips = [], []
    volume = 0

    def area(rows):
        # Signed areas of closed rings. Openings run in the opposite direction.
        x, y = rows[:, :, 0], rows[:, :, 1]
        return (x * np.roll(y, -1, axis=1) - y * np.roll(x, -1, axis=1)).sum(axis=1) / 2

    for ring in (profile.exterior, *profile.interiors):
        lower = np.asarray(ring.coords)[:-1]
        # Leave the Ø8.2 / Ø8.3 dowel bores cylindrical right up to the face.
        span = np.ptp(lower, axis=0)
        dowel = any(np.allclose(span, diameter) for diameter in (8.2, 8.3))
        if dowel:
            levels = heights[[0, -1]]
            rows = np.stack([lower, lower])
        else:
            # With the wood on the left, intersect consecutive parallel offsets.
            edges = np.roll(lower, -1, axis=0) - lower
            normals = np.column_stack((-edges[:, 1], edges[:, 0])) / np.linalg.norm(edges, axis=1)[:, None]
            bisector = normals + np.roll(normals, 1, axis=0)
            direction = bisector / (bisector * normals).sum(axis=1)[:, None]
            levels = heights
            rows = lower + offsets[:, None, None] * direction
        rings.append(rows[-1])
        n = len(lower)
        i = np.arange(n * (len(levels) - 1)).reshape(-1, n)
        j = np.roll(i, -1, axis=1).ravel()
        i = i.ravel()
        vertices = np.column_stack((rows.reshape(-1, 2), np.repeat(levels, n)))
        faces = np.vstack((np.column_stack((i, j, j + n)), np.column_stack((i, j + n, i + n))))
        strip = tr.Trimesh(vertices, faces)
        if dowel:
            assert np.allclose(strip.face_normals[:, 2], 0)
        else:
            assert np.all(strip.face_normals[:, 2] > 0)
        strips.append(strip)
        # Cross-section area varies quadratically along each chord.
        areas = area(rows)
        mid = area((rows[1:] + rows[:-1]) / 2)
        volume += np.dot(np.diff(levels), areas[:-1] + 4 * mid + areas[1:]) / 6
    face = sh.Polygon(rings[0], rings[1:])
    assert face.is_valid and profile.covers(face)
    return face, strips, volume


def engraved_top(profile, thickness, mark, *, depth=3, roundover=0):
    """Keep the original underside and replace the top face with a pocketed one."""
    assert mark.is_empty or (profile.contains(mark) and profile.boundary.distance(mark) > 3)
    board = tr.creation.extrude_polygon(profile, thickness - roundover, engine='earcut')
    board.update_faces(board.face_normals[:, 2] < .5)
    pieces = [board]
    surface = profile
    volume = profile.area * (thickness - roundover)
    if roundover:
        surface, strips, rim_volume = rounded_rim(profile, thickness, roundover)
        assert mark.is_empty or (surface.contains(mark) and surface.boundary.distance(mark) > .9)
        pieces.extend(strips)
        volume += rim_volume
    # The centres of enclosed letters remain level with the rest of the top face.
    for face in sh.get_parts(surface.difference(mark)):
        verts, faces = tr.creation.triangulate_polygon(face, engine='earcut')
        pieces.append(tr.Trimesh(np.column_stack([verts, np.full(len(verts), thickness)]), faces))
    for stroke in mark.geoms:
        pocket = tr.creation.extrude_polygon(stroke, depth, engine='earcut')
        pocket.update_faces(pocket.face_normals[:, 2] < .5)
        pocket.invert()
        pieces.append(pocket.apply_translation([0, 0, thickness - depth]))
    result = tr.util.concatenate(pieces)
    result.merge_vertices()
    assert result.is_volume
    assert math.isclose(result.volume, volume - mark.area * depth)
    return result
