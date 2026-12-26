"""Height fields in part coordinates. The two peaks and rim share the water datum."""
from pathlib import Path
from functools import lru_cache

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import Delaunay
import shapely as sh
import trimesh as tr

STOCK = {'Rainier': 36, 'StHelens': 30, 'Shore': 12}


@lru_cache(None)
def terrain(name):
    values = np.load(Path(__file__).with_name(name + '.npy'))
    smooth = gaussian_filter(values.astype(float), 1.65)
    return (smooth - smooth.min()) / np.ptp(smooth)


def surface(name, p, boundary):
    # East is +X, north is +Y. Taper each landform down to a level perimeter.
    x, y = p.T
    gap = sh.distance(sh.points(p), boundary)
    if name == 'Shore':
        field = terrain('Rainier')
        u, v = (x + 199) / 374, (116 - y) / 232
        fade = np.clip(gap / 15, 0, 1)
    else:
        field = terrain(name)
        u, v = .5 + x / 110, .5 - y / 110
        fade = np.clip(gap / 16, 0, 1)
    z = map_coordinates(field, [511*v, 511*u], order=1, mode='nearest')
    return 3 + (STOCK[name] - 3.2) * z * fade**2 * (3 - 2*fade)


def relief(name, polygon, pitch):
    polygon = sh.segmentize(sh.orient_polygons(polygon), pitch)
    rings = [np.asarray(r.coords)[:-1] for r in (polygon.exterior, *polygon.interiors)]
    rim = np.vstack(rings)
    x0, y0, x1, y1 = polygon.bounds
    grid = np.mgrid[x0:x1:pitch, y0:y1:pitch].reshape(2, -1).T
    grid = grid[sh.contains_xy(polygon.buffer(-pitch*.48), *grid.T)]
    xy = np.vstack((rim, grid))
    faces = Delaunay(xy).simplices
    tri = xy[faces]
    # Qhull may emit zero-area triangles on subdivided straight boundaries.
    a,b,c = tri.transpose(1,0,2)
    cross = (b[:,0]-a[:,0])*(c[:,1]-a[:,1]) - (c[:,0]-a[:,0])*(b[:,1]-a[:,1])
    faces = faces[(cross>1e-8) & sh.contains_xy(polygon, *tri.mean(axis=1).T)]
    heights = np.r_[np.full(len(rim), 3.), surface(name, grid, polygon.boundary)]
    top = tr.Trimesh(np.c_[xy, heights], faces, process=False)
    assert np.isclose(top.area_faces.dot(top.face_normals[:,2]), polygon.area)
    # Mirror the triangulation on the flat underside. Join every ring explicitly,
    # including the channel boundary, without changing its winding.
    n = len(xy)
    start = np.arange(len(rim))
    end = start + 1
    for last, length in zip(np.cumsum(list(map(len,rings))), map(len,rings)):
        end[last-1] = last-length
    walls = np.vstack((np.c_[start,start+n,end],np.c_[end,start+n,end+n]))
    mesh = tr.Trimesh(np.vstack([top.vertices,np.c_[xy,np.zeros(n)]]),
                      np.vstack([faces,faces[:,::-1]+n,walls]), process=False)
    assert mesh.is_volume, name
    return mesh
