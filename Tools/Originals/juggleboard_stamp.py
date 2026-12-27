"""Recess the original EigenArts figure in Compact and Modular boards, in millimetres."""
import math

from ezdxf.math import Bezier4P, Vec2
import numpy as np
import shapely as sh
import trimesh as tr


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


def engraved_top(profile, thickness, centre=(-447, -60), height=50):
    """Keep the original underside and replace the top face with a pocketed one."""
    mark = figure(centre, height)
    depth = 3
    assert profile.contains(mark) and profile.boundary.distance(mark) > 3
    board = tr.creation.extrude_polygon(profile, thickness, engine='earcut')
    board.update_faces(board.face_normals[:, 2] < .5)
    verts, faces = tr.creation.triangulate_polygon(profile.difference(mark), engine='earcut')
    surface = tr.Trimesh(np.column_stack([verts, np.full(len(verts), thickness)]), faces)
    pieces = [board, surface]
    for stroke in mark.geoms:
        pocket = tr.creation.extrude_polygon(stroke, depth, engine='earcut')
        pocket.update_faces(pocket.face_normals[:, 2] < .5)
        pocket.invert()
        pieces.append(pocket.apply_translation([0, 0, thickness - depth]))
    result = tr.util.concatenate(pieces)
    result.merge_vertices()
    assert result.is_volume
    assert math.isclose(result.volume, profile.area * thickness - mark.area * depth)
    return result
