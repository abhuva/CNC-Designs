"""Generate review meshes from untouched DXFs. Coordinates and viewer dimensions in mm."""
from pathlib import Path
import math, json, hashlib, sys
import ezdxf
from ezdxf.path import make_path
import shapely as sh
from shapely.affinity import translate, rotate, scale
import trimesh as tr
import numpy as np

HERE = Path(__file__).resolve().parent
PROJECTS = HERE.parents[1] / 'Projects'
COLORS = ['Red','Blue','Gold','Green','Teal']
def check(root):
    checks=json.loads((root/'Originals.json').read_bytes())
    assert len(checks)==len(list((root/'DXF').rglob('*.dxf')))
    for record in checks:
        file=root/record['file']
        assert hashlib.sha256(file.read_bytes()).hexdigest()==record['sha256'], file
        doc=ezdxf.readfile(file)
        assert doc.units==4 and len(doc.modelspace())==record['entities']
        assert not doc.audit().errors
    print(root.name,len(checks),'source checksums and audits passed',flush=True)

def polygons(file,layer='0',minimum=100,*,underside_width=None):
    lines=[]
    sheet = ezdxf.readfile(file).modelspace()
    if underside_width:
        from juggleboard_lanes import flip_sheet
        flip_sheet(sheet, underside_width)
    kinds = {'ARC','CIRCLE','LINE','SPLINE'}
    if file.name in ('Middle.dxf','Bottom.dxf'):
        kinds.add('LWPOLYLINE')
    for entity in sheet:
        if entity.dxf.layer==layer and entity.dxftype() in kinds:
            points=[tuple(p)[:2] for p in make_path(entity).flattening(.04,12)]
            lines.append(sh.LineString(np.round(points,4)))
    poly,cuts,dangles,invalid=sh.polygonize_full(sh.get_parts(sh.union_all(lines)))
    if cuts.length+dangles.length+invalid.length>.01:
        print(file.name,layer,'unpolygonized mm',round(cuts.length+dangles.length+invalid.length,3))
    return sorted([p for p in poly.geoms if p.area>minimum],key=lambda p:-p.area)

def centre(p):
    x,y,a,b=p.bounds
    return translate(p,-(x+a)/2,-(y+b)/2)

def slab(p,t=12):
    return tr.creation.extrude_polygon(p,t,engine='earcut')

def matrix(pos=(0,0,0),z=0,x=0):
    m=tr.transformations.euler_matrix(math.radians(x),0,math.radians(z))
    m[:3,3]=pos
    return m

class Model:
    def __init__(self,name):
        self.data={'name':name,'models':{},'views':{}}
        self.cache={}
    def mode(self,key,title,note,dir=(-.66,-1.5,1.52),width=1480,height=1030,margin=1.12):
        self.items=[]
        self.data['views'][key]=[dir,width,height,margin,title,note]
        self.data['models'][key]=self.items
    def add(self,key,geometry,color,pose=None,shift=(0,0,0),role='wood',index=-1):
        if key not in self.cache:
            geom=geometry() if callable(geometry) else geometry
            geom.update_faces(geom.nondegenerate_faces())
            geom.remove_unreferenced_vertices()
            assert geom.volume>0 and np.isfinite(geom.vertices).all(),key
            self.cache[key]=[np.round(geom.vertices,4).tolist(),geom.faces.tolist()]
        self.items.append([key,color,(matrix() if pose is None else pose).round(7).tolist(),shift,role,index])
    def ball(self,pos,i,r=40,role='ball',color=None,shift=(0,0,80)):
        self.add('sphere'+str(r),lambda:tr.creation.icosphere(subdivisions=3,radius=r),color or COLORS[i%5],matrix(pos),shift,role,i)
    def rod(self,a,b,r,color='Cord',role='line',idx=-1):
        v=np.subtract(b,a)
        m=tr.geometry.align_vectors([0,0,1],v/np.linalg.norm(v))
        m[:3,3]=np.add(a,b)/2
        k=f'rod{r}_{np.linalg.norm(v):.3f}'
        self.add(k,lambda:tr.creation.cylinder(r,np.linalg.norm(v),sections=16),color,matrix()@m,role=role,index=idx)
    def save(self,root):
        self.data['meshes']=self.cache
        (root/'view.json').write_text(json.dumps(self.data,separators=(',',':')),encoding='utf-8')

def ball_rise(bottom, top, roundover=0, base=None):
    """Height above the resting position on the centreline of either board."""
    # Sample every 0.25 mm, starting 10 mm before the taper. An angled rail
    # can touch the ball before its centre reaches the end of the parallel run.
    stations = np.linspace(240, 400, 641)
    centres = sh.points(stations, np.zeros_like(stations))
    def support(gap):
        return np.sqrt(np.maximum(0, 40**2 - gap**2))
    gap = sh.distance(top, centres)
    # At contact the ball and roundover centres are one combined radius
    # apart. Zero radius recovers the original square V1 edge.
    upper = 12 - roundover + np.sqrt(np.maximum(0, (40 + roundover)**2 - (gap + roundover)**2))
    height = np.maximum(support(sh.distance(bottom, centres)), upper)
    rest = math.sqrt(40**2 - 35**2)
    assert math.isclose(height[-1], rest, abs_tol=.05)
    assert math.isclose(height[0], support(bottom.distance(sh.Point(0, 0))), abs_tol=.01)
    height[-1] = rest  # Use the exact pocket radius at rest, independent of tessellation.
    roll = dict(start=stations[0], rise=(height - rest).round(5).tolist())
    if base is not None:
        assert np.all(np.hypot(sh.distance(base, centres), height + 12) > 40)
        # With no slip, horizontal travel per radian equals the vertical
        # distance from the ball centre to the active contact point.
        arm = np.where(upper >= height, (height - 12 + roundover) * 40 / (40 + roundover), height)
        rate = 1 / arm
        turns = np.cumsum(np.diff(stations) * (rate[:-1] + rate[1:]) / 2)
        roll.update(rollingRadius=arm[0], radians=np.r_[0, turns].round(7).tolist())
    return roll


def board_magnets(model, profiles, thickness, track):
    """Check all four edges against the reimported sheets, then place the blocks."""
    from magnet_joint import HARDWARE, WALL, blocks

    width = 120 if track else 600
    # Compare the complete reimported lane profiles, including all curved rails.
    cutouts = sh.get_parts(profiles['Bottom'].difference(profiles['Middle']))
    assert len(cutouts) == (10 if track else 14)
    assert profiles['Middle'].union(sh.union_all(cutouts)).equals(profiles['Bottom'])
    for slot in cutouts:
        assert math.isclose(profiles['Bottom'].exterior.distance(slot), WALL)
        assert all(p.covers(slot) for p in (profiles['Top'], profiles['Bottom']))
    for key, size, setback in HARDWARE:
        length, depth, height = size
        assert height < thickness
        for station, cy, angle in blocks(setback, width):
            cx = station - 480
            w, h = (depth, length) if angle else (length, depth)
            footprint = sh.box(cx - w/2, cy - h/2, cx + w/2, cy + h/2)
            assert sum(slot.buffer(1e-6).covers(footprint) for slot in cutouts) == 1, (key, cx, cy)
            model.add(key, lambda: tr.creation.box(size), 'Steel' if key == 'Magnet' else 'Bar',
                      matrix((cx, cy, thickness * 1.5), z=angle), (0, 0, 60), 'magnet')


def trimmed_middle(profile, thickness, half_width, drawing):
    """Keep the glue line flat. Skim just the part outside the body."""
    from juggleboard_lanes import FACE_TRIM, STATIONS
    plane = thickness - FACE_TRIM
    outside = profile.intersection(sh.box(-480, half_width, 480, half_width+8))
    tabs = sh.MultiPolygon([p for p in sh.get_parts(outside) if p.area > 0])
    assert len(tabs.geoms)==len(STATIONS)
    # Confirm the CAM rectangles cover the four complete noses and no body.
    cuts = [sh.Polygon([(y-480,half_width-x) for x,y in e.get_points('xy')])
            for e in ezdxf.readfile(drawing).modelspace() if e.closed and e.dxf.layer==f'Skim_{FACE_TRIM:g}mm']
    assert len(cuts)==len(STATIONS)
    assert profile.intersection(sh.union_all(cuts)).symmetric_difference(tabs).area < 1e-6
    main = profile.difference(tabs)
    lower = slab(profile, plane)
    lower.update_faces(lower.face_normals[:,2] < .5)
    # Keep the collinear endpoints of each tab on the vertical step.
    faces = sh.get_parts(sh.constrained_delaunay_triangles(main))
    xy = sh.get_coordinates(faces).reshape(-1,4,2)[:,:3].reshape(-1,2)
    vertices, indices = np.unique(xy, axis=0, return_inverse=True)
    upper = tr.creation.extrude_triangulation(vertices, indices.reshape(-1,3), FACE_TRIM)
    upper.apply_translation([0,0,plane])
    upper.update_faces(upper.face_normals[:,2] > -.5)
    pieces = [lower, upper]
    for tab in sh.get_parts(tabs):
        vertices, faces = tr.creation.triangulate_polygon(tab, engine='earcut')
        pieces.append(tr.Trimesh(np.column_stack([vertices,np.full(len(vertices),plane)]),faces))
    result = tr.util.concatenate(pieces)
    result.merge_vertices()
    assert result.is_volume and math.isclose(result.volume, profile.area*thickness-tabs.area*FACE_TRIM)
    return result


def board(root, *, original=False, track=False, magnetic=False, cord=False):
    from juggleboard_lanes import LOWER_LANE_WIDTH, TAB_RADIUS, curved_sheet, lane_sections
    from juggleboard_stamp import engraved_base, engraved_top, engraving, signature

    model=Model('Tracks' if track else 'Juggleboard')
    half_width = 60 if track else 300
    archive = root if original else PROJECTS / model.data['name'] / 'v1.0'
    if cord and (not track or magnetic or original):
        raise ValueError('Cord Tracks requires its own three-sheet lane')
    jointed = magnetic or cord
    cuts = root / "DXF" if cord else root / ('Curved' if magnetic else 'Plain')
    dx = archive / 'DXF'
    thickness, radius = 12, 40
    stack = ('Bottom', 'Top') if original else ('Bottom', 'Middle', 'Top')
    profiles = {}
    for key in stack:
        source = 'Bottom' if key == 'Middle' else key
        drawing = next(dx.glob('*_'+source+'.dxf'))
        if not original:
            output = cuts / ('Plain-Lower.dxf' if not jointed and key != 'Top' else f'{key}.dxf')
            if jointed or key != 'Middle':
                curved_sheet(drawing, output, track=track, magnets=magnetic, cord=cord)
            drawing = output
        # A single lane's Top opening has more area than the wood around it.
        edge = -TAB_RADIUS if jointed and key != 'Top' else 0
        flip = 2*half_width if jointed and key == 'Bottom' else None
        poly, = (p for p in polygons(drawing, underside_width=flip)
                 if np.allclose(p.bounds, (edge, 0, 2 * half_width, 960)))
        if not magnetic or key != 'Middle':
            assert len(poly.interiors) == (5 if track else 9)
        profiles[key]=rotate(translate(poly,-half_width,-480),-90,origin=(0,0))
    rail_z=(len(stack)-1)*thickness
    height=len(stack)*thickness
    support = profiles[stack[-2]]
    half_gap=support.distance(sh.Point(0,0))
    ball_z=rail_z+math.sqrt(radius**2-half_gap**2)
    assert math.isclose(half_gap,30 if original else LOWER_LANE_WIDTH / 2)
    roundover = 0 if original else thickness / 2
    model.data['roll'] = ball_rise(support, profiles['Top'], roundover, None if original else profiles['Bottom'])
    pocket_radius = 35
    pocket_z = rail_z + math.sqrt(radius**2 - pocket_radius**2)
    top = profiles['Top']
    if original:
        assert pocket_z < ball_z < radius
        model.mode('compact','Original lanes','The 2021 drawing uses two sheets. The balls need clearance underneath.')
        deck = slab(top, thickness)
    else:
        assert pocket_z - thickness < radius < pocket_z < ball_z
        if track:
            model.mode('single','One track','Use one track on its own or add another at either side.' if jointed else 'One independent lane on eight rubber feet.',(-1,-1.35,1.45))
        else:
            model.mode('compact','Curved lanes',f'Three 12 mm sheets give a rigid Ø80 mm ball {pocket_z-radius:.2f} mm of clearance in a pocket and {ball_z-radius:.2f} mm along the straight run.')
        mark = sh.MultiPolygon()
        if not cord:
            if track:
                mark = signature(centre=(-460, 0), height=26, initial=True)
                engraving(mark, cuts / 'E-engrave-3mm.dxf', half_width=half_width)
            else:
                mark = signature(centre=(top.bounds[0] + 33, 0), height=51.3)
                engraving(mark, cuts / "EigenArts-engrave-3mm.dxf", half_width=half_width)
            _, y0, _, y1 = mark.bounds
            assert math.isclose(y0, -y1, abs_tol=.01)
            assert top.boundary.distance(mark) >= roundover + .95
        deck = engraved_top(top, thickness, mark, roundover=roundover)
        lane_sections(cuts, radius, thickness, roundover, half_gap, pocket_radius,
                      top.distance(sh.Point(0, 0)), magnetic=magnetic)
    for j,key in enumerate(stack):
        if not original and key == 'Bottom':
            sheet = engraved_base(profiles[key], thickness, cuts, track=track, magnetic=magnetic,
                                  logo=not cord)
        elif jointed and key == 'Middle':
            sheet = trimmed_middle(profiles[key], thickness, half_width, cuts/'Middle-Tab-Skim-0.5mm.dxf')
        else:
            sheet = deck if key == 'Top' else slab(profiles[key], thickness)
        if cord and key == 'Middle':
            import cord_joint as joint
            joint.channels(cuts)
            for station in joint.STATIONS:
                x = station-480
                groove = tr.creation.box((joint.GROOVE,128,joint.GROOVE+1),
                                         matrix((x,0,joint.FLOOR+(joint.GROOVE+1)/2)))
                original_volume = sheet.volume
                sheet = tr.boolean.difference([sheet,groove],engine='manifold')
                assert sheet.is_volume and math.isclose(original_volume-sheet.volume,
                    joint.GROOVE**2 * joint.WIDTH, abs_tol=.5)
        model.add(key,sheet,'Maple' if key=='Top' else 'Honey',
                  matrix((0,0,thickness*j)),(0,0,40*j))
    if magnetic:
        board_magnets(model, profiles, thickness, track)
    for j in range(1 if track else 5):
        x=400 if j%2 else -400
        y=half_width-60-120*j
        for station in (-220,0,220):
            point=sh.Point(station,y)
            assert math.isclose(support.distance(point),half_gap)
            assert math.hypot(profiles['Top'].distance(point),ball_z-height)>radius
        pocket=sh.Point(x,y)
        assert math.isclose(support.distance(pocket),pocket_radius,abs_tol=.04)
        assert math.isclose(profiles['Top'].distance(pocket),40,abs_tol=.04)
        model.ball((x,y,pocket_z),j,radius,shift=(0,0,40*(len(stack)-1)))
    dx,dy = (460,32.5) if track else (450,180)
    for x in (-dx,dx):
        for y in (-dy,dy):
            assert all(p.distance(sh.Point(x,y)) >= 4 for p in profiles.values())
            model.rod((x,y,0),(x,y,height),4,'Walnut','dowel')
    if track and jointed:
        joined_tracks(model, staggered=magnetic)
    model.save(root)


def joined_tracks(model, *, staggered=True):
    """Instance the complete single-track assembly in each supported layout."""
    def populate(centres):
        for i, (x, y) in enumerate(centres):
            for name, color, pose, shift, role, index in model.data['models']['single']:
                placement = matrix((x, y, 0)) @ pose
                if role == 'ball':
                    placement[0,3] = x + (400 if i % 2 else -400)
                    color, index = COLORS[i], i
                model.add(name, None, color, placement, (0, y * .1, shift[2]), role, index)

    for count, key, label in ((3,'trio','Three tracks'), (5,'five','Five tracks')):
        model.mode(key, label, f'{count} identical tracks joined along their long edges. The lanes are 120 mm apart.')
        populate((0, (i - count // 2) * 120) for i in range(count))

    if not staggered:
        return
    # Two rows of two. Centre the entire layout and keep each ball in its own lane.
    centres = [(-720, -60), (240, -60), (-240, 60), (720, 60)]
    model.mode('staggered', 'Half-track offset',
               'One row is shifted by 480 mm. Each ball still rolls between the two pockets of its own track.',
               dir=(-.65, -1, 2.4))
    model.data['roll']['centres'] = {'staggered': [x for x, _ in centres]}
    populate(centres)


def original_tracks(root):
    from juggleboard_stamp import engraved_top, figure

    model=Model('Tracks')
    dx=root/'DXF'
    sheets=[polygons(next(dx.glob('*_'+a+'.dxf'))) for a in ['Bottom','Top']]
    lanes=[min((p for p in pp if len(p.interiors)==5),key=lambda p:p.bounds[0]) for pp in sheets]
    bottom,top=[rotate(centre(poly),-90) for poly in lanes]
    model.data['roll'] = ball_rise(bottom, top)
    for x in (-400,400):
        assert math.isclose(bottom.distance(sh.Point(x,0)),35,abs_tol=.04)
        assert math.isclose(top.distance(sh.Point(x,0)),40,abs_tol=.04)
    # One stamp per removable lane, between its two left connector holes.
    deck=engraved_top(top,12,figure(centre=(-460,0),height=36))
    long=[next(p for p in pp if len(p.interiors)==10) for pp in sheets]
    short=next(p for p in polygons(dx/'Juggleboard_Modular.dxf') if p.bounds[1]>970 and len(p.interiors)==6)
    for n,key,title in [(3,'trio','Three lanes'),(5,'five','Five lanes'),(1,'single','Single lane')]:
        model.mode(key,title,'The rounded connector corners face outwards under the lane ends. The 120 mm pitch leaves 2 mm between adjacent lanes.' if n>1 else 'A single 118 × 960 mm lane with two 12 mm layers. Connector holes remain open.')
        base=24 if n>1 else 0
        for i in range(n):
            y=(i-(n-1)/2)*120
            shift=(0,y*.40,110)
            model.add('lane0',lambda:slab(bottom),'Honey',matrix((0,y,base)),(0,y*.40,48))
            model.add('lane1',deck,'Maple',matrix((0,y,base+12)),shift)
            model.ball((400 if i%2 else -400,y,base+12+math.sqrt(40**2-35**2)),i,shift=shift)
            if n>1:
                for x in [-460,460]:
                    for off in (-32.5,32.5):model.rod((x,y+off,0),(x,y+off,40),4,'Walnut','dowel')
        if n>1:
            for side in (-1,1):
                for j in (0,1):
                    # Both drawings put the R20 corners on the negative X edge
                    # after orienting the bars. Mirror only the right-hand pair.
                    poly=rotate(centre(short),-90,origin=(0,0)) if n==3 else centre(long[j])
                    if side>0:poly=scale(poly,-1,1,origin=(0,0))
                    x=side*462.5
                    # The outside edge is flush with the lane ends and loses
                    # 20 mm at each corner. The full-width straight edge faces in.
                    for end,span in ((480,120*n-40),(445,120*n)):
                        ys=[v for u,v in poly.exterior.coords if math.isclose(x+u,side*end)]
                        assert ys and math.isclose(max(ys)-min(ys),span)
                    holes=sorted((round(h.centroid.x+x,3),round(h.centroid.y,3)) for h in poly.interiors)
                    assert holes==[(side*460,(i-(n-1)/2)*120+d) for i in range(n) for d in (-32.5,32.5)]
                    model.add(f'link{n}_{j}_{side}',lambda:slab(poly),'Teal',matrix((x,0,j*12)),(0,0,-28*(1-j)))
    model.save(root)

def puzzle(root):
    model=Model('Puzzle')
    layouts=sorted((root/'DXF').glob('*.dxf'))
    pp=polygons(layouts[0])
    assert len(pp)==8
    fit=[]
    model.mode('fit','Assembled','Four profiles from the full drawing form a 400 mm square. The viewer uses 12 mm for display. No stock thickness is specified.',(-.4,-1.1,1.7),1310,1090)
    for poly in pp:
        if poly.bounds[1]>=500:continue
        side=int(poly.centroid.x>225)
        row=int(poly.centroid.y>225)
        part=translate(poly,-200-50*side,-200-50*row)
        idx=2*row+side
        fit.append(part)
        model.add('tile'+str(idx),slab(part),['Teal','Gold','Maple','Coral'][idx],matrix(),((2*side-1)*48,(2*row-1)*48,0))
    assert abs(sum(p.area for p in fit)-sh.union_all(fit).area)<.01
    assert len(fit)==4
    for i,f in enumerate(layouts):
        layout=polygons(f)
        assert len(layout)==[8,8,2,2][i]
        model.mode('sheet'+str(i),['Full sheet','Offcuts','Offcut 1','Offcut 2'][i],f.name+' · Parts at the original offsets. The 500 × 1000 guide rectangle is hidden.',(0,-.8,2.1))
        x,y,a,b=sh.union_all(layout).bounds
        for k,poly in enumerate(layout):
            model.add(f'{i}-{k}',slab(rotate(translate(poly,-(x+a)/2,-(y+b)/2),-90,origin=(0,0))),'Maple')
    model.save(root)

def studies(root):
    model=Model('Domino · Original studies')
    dx=root/'DXF'
    model.mode('deck','V1 deck','600 × 960 base with 30 internal contours. Sheet thickness is illustrative. Open construction geometry is hidden.')
    model.add('deck',slab(rotate(centre(polygons(dx/'Domino V1.dxf')[0]),-90)),'Maple')
    for layer,t in [('Plates',6),('Draw',12)]:
        pp=polygons(dx/'Domino Board.dxf',layer)
        model.mode(layer,layer+' layer',f'{len(pp)} closed parts from the {layer} layer. The {t} mm thickness is for display.')
        x,y,a,b=sh.union_all(pp).bounds
        for i,p in enumerate(pp):
            model.add(layer+str(i),slab(translate(p,-(x+a)/2,-(y+b)/2),t),['Teal','Maple','Gold'][i%3])
    model.save(root)

def newton_profiles(source):
    """Photo-matched assembly from the four-sided study. Source coordinates in mm."""
    layer0=polygons(source,'0',1800)
    braces=polygons(source,'layer 1',1800)
    middle=polygons(source,'Layer Unterteil 1',1800)
    faces=polygons(source,'Layer Unterteil 2',1800)
    # Layer 0 carries the mortises. The large centre opening has a line gap
    # at a corner in the source, so use its straight limits and R40 arcs.
    outline=next(p for p in layer0 if p.bounds[1]>1000)
    outline=translate(outline,-400,-1506)
    window=sh.box(-340,-314,340,314).buffer(40,quad_segs=32)
    perimeter=sh.Polygon(outline.exterior).difference(window)
    bores=[sh.Polygon(h) for h in outline.interiors if h.bounds[2]-h.bounds[0]>7]
    slots=[p for p in bores if p.area>300]
    assert len(slots)==10 and len(bores)==30
    # Only the four perimeter members, excluding the stock/centre rectangle.
    def rails(parts):
        return [translate(p,-400,-1506) for p in parts if p.area<150000]
    face=rails(faces)
    clearances=[sh.Polygon(h) for p in rails(middle) for h in p.interiors
                if math.isclose(h.bounds[2]-h.bounds[0],35,abs_tol=.01)]
    legs=[sh.Polygon(h) for p in face for h in p.interiors
          if math.isclose(h.bounds[2]-h.bounds[0],7,abs_tol=.01)]
    assert len(face)==4 and len(clearances)==20 and len(legs)==40
    stations=[]
    for hole in clearances:
        x,y=(round(v,3) for v in hole.centroid.coords[0])
        dx,dy=(7,0) if abs(x)>abs(y) else (0,7)
        for sign in (-1,1):
            point=sh.Point(x+sign*dx,y+sign*dy)
            assert sum(p.centroid.distance(point)<.01 for p in legs)==1
        stations.append((x,y))
    assert math.isclose(sum(p.area for p in face),sh.union_all(face).area)
    # Combine the V2 slot and access patterns into the requested middle layer.
    core=perimeter.difference(sh.union_all(bores+clearances))
    # The outer cover has half-round finger openings at the ten side tabs.
    doc=ezdxf.readfile(source)
    scallops=[sh.Point(e.dxf.center.x-400,e.dxf.center.y-1506).buffer(55,quad_segs=32)
              for e in doc.modelspace().query('ARC')
              if e.dxf.layer=='Layer Oberteil2' and abs(e.dxf.radius-55)<.001]
    assert len(scallops)==10
    cover=perimeter.difference(sh.union_all(scallops+[p for p in bores if p.area<300]))
    assert all(cover.contains(hole) for hole in clearances)
    assert all(cover.disjoint(slot) for slot in slots)
    assert all(p.is_valid for p in [core,cover,*face])
    # The assembly drawing shows a mitred 800 mm frame and a second 820 mm
    # frame with mortises. Keep their true tabs, corner radii and dowel holes.
    rails_a=[p for p in layer0 if p.bounds[2]<=825 and p.bounds[3]<900 and len(p.interiors)==4]
    wall_a=sh.union_all(rails_a)
    wall_b=next(p for p in layer0 if len(p.interiors)==23)
    assert len(rails_a)==4 and wall_a.geom_type=='Polygon'
    sides=[]
    for x0,p in [(400,wall_a),(1300,wall_b)]:
        corners=[translate(q,-x0,0) for q in braces if q.bounds[3]<900 and abs(q.centroid.x-x0)<420]
        assert len(corners)==4
        sides.append((translate(p,-x0,0),corners))
    # Check that every top and bottom tab clears its matching mortise.
    for axis,(wall,_) in enumerate(sides):
        for z in (-24,800):
            tabs=wall.intersection(sh.box(-500,z+.01,500,z+23.99))
            assert len(tabs.geoms)==2+axis
            for tab in tabs.geoms:
                left,_,right,_=tab.bounds
                for sign in (-1,1):
                    y=sign*380
                    x=sign*406
                    section=sh.box(x-6,left,x+6,right) if axis else sh.box(left,y-6,right,y+6)
                    assert any(slot.contains(section) for slot in slots)
    # Use the joint lines from the study. Extend each through the curved
    # edge so small gaps in the drawing cannot leave two rails connected.
    def divide(poly,layer,offset,match):
        edges=[poly.boundary]
        for e in doc.modelspace().query('LINE'):
            if e.dxf.layer!=layer:continue
            a,b=(np.array(pt)[:2]-offset for pt in (e.dxf.start,e.dxf.end))
            if not match(a,b):continue
            extension=(b-a)*.06
            seam=sh.LineString([a-extension,b+extension])
            edges.append(seam)
        cells=sh.polygonize(sh.get_parts(sh.union_all(edges)))
        pieces=[q for q in cells.geoms if poly.contains(q.representative_point())]
        assert len(pieces)==4 and min(p.area for p in pieces)>20000,[(p.bounds,p.area) for p in pieces]
        assert math.isclose(sum(p.area for p in pieces),poly.area)
        return pieces

    covers=divide(cover,'Layer Oberteil2',(400,1506),
                  lambda a,b:abs(abs(b[0]-a[0])-104)<.01 and abs(a[1])<300)
    cores=divide(core,'0',(400,1506),
                 lambda a,b:abs(abs(b[1]-a[1])-115)<.01 and abs(a[1])<400)
    walls=[[translate(p,-400,0) for p in rails_a],
            divide(sides[1][0],'0',(1300,0),
                   lambda a,b:abs(abs(a[0])-410)<.01 and 70<abs(b[1]-a[1])<71)]
    return (covers,cores,face),[(rails,corners) for rails,(_,corners) in zip(walls,sides)],stations


def dowels(parts):
    # One pin per aligned set of 8.2 mm bores, even through three sheets.
    return sorted(tuple(round(v,3) for v in sh.Polygon(h).centroid.coords[0])
                  for part in parts for h in part.interiors
                  if abs(h.bounds[2]-h.bounds[0]-8.2)<.01)


def outward(p,centre_y=0):
    x,y=p.centroid.coords[0]
    y-=centre_y
    return (np.sign(x),0) if abs(x)>abs(y) else (0,np.sign(y))


def bow():
    """U-bolt in the XZ plane with Z=0 at the exposed face."""
    # The drawing fixes the 14 mm leg pitch. Hardware section is illustrative.
    pts=[(-7,0,-21)]+[(7*math.cos(t),0,7+7*math.sin(t)) for t in np.linspace(math.pi,0,25)]+[(7,0,-21)]
    return tr.creation.sweep_polygon(sh.Point(0,0).buffer(2.5,quad_segs=4),np.array(pts),engine='earcut')


def nut():
    hexagon=sh.Polygon([(5.3*math.cos(t),5.3*math.sin(t)) for t in np.arange(6)*math.pi/3])
    return slab(hexagon.difference(sh.Point(0,0).buffer(2.55,quad_segs=6)),5)


def link(height):
    # A separate coloured link like the ones visible in the assembled example.
    r=6
    pts=[(0,r*math.cos(t),height-r+r*math.sin(t)) for t in np.linspace(0,math.pi,15)]
    pts+=[(0,r*math.cos(t),6+r+r*math.sin(t)) for t in np.linspace(math.pi,math.pi*2,15)]
    pts.append(pts[0])
    return tr.creation.sweep_polygon(sh.Point(0,0).buffer(1.7,quad_segs=3),np.array(pts),engine='earcut')


def newton_assembly(model,source):
    layers,sides,stations=newton_profiles(source)
    model.mode('frame','Newton','Pull a ball down and its partner rises on the opposite side.',(1.23,-1.47,.94),1250,1190,1.10)
    # Each part has a list of relative moves in mm over slider intervals.
    # The first move of an end panel is omitted when inspecting it alone.
    paths=model.data['explosion']=[]
    def part(key,geometry,color,pose,role,end,moves,index=-1):
        model.add(key,geometry,color,pose,(0,0,end),role,index)
        paths.append(moves)

    def lift(end):
        return (0,15,0,0,end*235)

    def spread(poly):
        u,v=outward(poly)
        return (80,100,u*105,v*105,0)

    def stack(end,depth):
        return [lift(end),(32,64,0,0,end*depth*175)]

    pins=dowels(layers[0])
    assert len(set(pins))==20 and pins==dowels(layers[1])==dowels(layers[2])
    for end in (-1,1):
        for depth,(key,pieces) in enumerate(zip(('guideFace','clearance','cover'),reversed(layers))):
            for i,p in enumerate(pieces):
                pose=matrix((0,0,418+end*(394+12*depth)))
                part(key+str(i),lambda:slab(p),'Gold' if depth==1 else 'Yellow',pose,'frame',end,
                     stack(end,depth)+[spread(p)])
        for x,y in pins:
            cover=next(p for p in layers[0] if sh.Polygon(p.exterior).contains(sh.Point(x,y)))
            pose=matrix((x,y,424+end*406))
            part('panelPin',lambda:tr.creation.cylinder(4,36,sections=24),'Walnut',pose,'dowel',end,
                 stack(end,2)+[(15,32,0,0,end*94),spread(cover)])

    for axis,(rails,corners) in enumerate(sides):
        pins=dowels(rails)
        assert len(set(pins))==16 and pins==dowels(corners)
        for sign in (-1,1):
            # Local coordinates are horizontal, vertical and outward.
            # Isolate the front (A) or right (B) side facing the initial camera.
            panel = {(0, -1): 2, (1, 1): 3}.get((axis, sign), 0)
            def vector(u,v,w):
                return (sign*w,u,v) if axis else (u,sign*w,v)
            def pose(u,v,w):
                x,y,z=vector(u,v,w+(406 if axis else 380))
                return matrix((x,y,z+24),90 if axis else 0,90)
            # The extrusion points along +X or -Y after rotation.
            start=(-6 if axis else 6)*sign
            withdraw=(15,35,*vector(0,0,200)) if axis else (35,55,*vector(0,0,200))
            brace=(70,86,*vector(0,0,94))
            for k,poly in enumerate(rails):
                u,v=outward(poly,400)
                part(f'rail{axis}_{k}',lambda:slab(poly),'Lime',pose(0,0,start),'frame',panel,
                     [withdraw,(86,100,*vector(u*82,v*82,0))])
            for k,poly in enumerate(corners):
                part(f'brace{axis}_{k}',lambda:slab(poly),'Lime',pose(0,0,12+start),'frame',panel,
                     [withdraw,brace])
            for u,v in pins:
                part('sidePin',lambda:tr.creation.cylinder(4,24,sections=24),'Walnut',pose(u,v,6),'dowel',panel,
                     [withdraw,(55,70,*vector(0,0,80)),brace])
    # One U-bolt per pair of holes. Crossing cords run at two heights.
    for i in range(10):
        across=i<5
        row=sorted(x for x,y in stations if y< -400) if across else sorted(y for x,y in stations if x< -420)
        c=row[i%5]
        lo=74 if across else 86
        hi=848-lo
        def pos(side,z):
            return (c,side*440,z) if across else (side*455,c,z)
        for z in (lo,hi):
            model.rod(pos(-1,z),pos(1,z),1.85,idx=i)
            paths.append([])
        # Reused rope clip saddle, shown schematically on the lower return.
        offset=(0,160,0) if across else (160,0,0)
        part('splice',lambda:tr.creation.box((11,24,7)),'Steel',matrix(pos(0,lo),0 if across else 90),
             'splice',-1,[lift(-1),(32,64,0,0,110),(64,100,*offset)],i)
        for j,side in enumerate((-1,1)):
            assert pos(side,0)[:2] in stations
            model.rod(pos(side,lo),pos(side,hi),1.85,idx=i)
            paths.append([])
            for end in (-1,1):
                pose=matrix(pos(side,424+end*388),90 if across else 0,180 if end==1 else 0)
                x,y,z=pos(side,424+end*388)
                face=next(p for p in layers[2] if p.contains(sh.Point(x,y)))
                moves=[lift(end),spread(face)]
                part('bow',bow,'Steel',pose,'bolt',end,moves+[(64,80,0,0,-end*92)],i)
                for d in (-7,7):
                    where=(x if across else x+d,y+d if across else y,z+end*14.5-2.5)
                    part('nut',nut,'Steel',matrix(where),'nut',end,moves+[(64,80,0,0,end*75)],i)
                part('clip'+str(lo),lambda:link(lo-36+3),COLORS[i%5],pose,'guide',end,[],i)
            delta=[174,-65,30,-173,130,-120,160,-20,125,-162][i]
            model.ball(pos(side,424+side*delta),i,31,'handle',COLORS[(i+j*2)%5])
            paths.append([])
    assert len(paths)==len(model.items)
    # At full separation even the axis-aligned bounds of the visible
    # components must be disjoint. Check the same meshes as the viewer.
    bounds=[]
    for (key,_,transform,_,role,_),path in zip(model.items,paths):
        if role in ('line','handle','guide'):
            assert not path
            continue
        pose=np.array(transform)
        points=np.array(model.cache[key][0])@pose[:3,:3].T+pose[:3,3]
        points+=np.sum([step[2:] for step in path],axis=0)
        bounds.append((points.min(axis=0),points.max(axis=0)))
    assert len(bounds)==290
    for i,(lo,hi) in enumerate(bounds):
        for other_lo,other_hi in bounds[:i]:
            assert np.any((lo>other_hi)|(hi<other_lo)), 'Newton parts still touching in exploded view'


def newton(root):
    model=Model('Newton')
    sheets=sorted((root/'DXF').glob('Newton_V01_Part*.dxf'))
    assert len(sheets)==8
    groups=[polygons(f,minimum=1800) for f in sheets]
    assert list(map(len,groups))==[4,5,5,5,4,5,16,4]
    newton_assembly(model,root/'DXF/Studies/Newton_Test_v2.dxf')
    # Keep the sheet inventory check above. Only the V2 assembly goes into the viewer.
    for axis, panel in enumerate((2, 3)):
        keys = [part[0] for part in model.items if part[3][2] == panel]
        assert keys.count('sidePin') == 16
        assert all(keys.count(f'{kind}{axis}_{i}') == 1 for kind in ('rail', 'brace') for i in range(4))
    model.save(root)

if __name__=='__main__':
    builders = {'Magnets-Juggleboard': lambda root: board(root, magnetic=True),
                'Magnets-Tracks': lambda root: board(root, track=True, magnetic=True),
                'Juggleboard': board, 'Juggleboard/v1.0': lambda root: board(root, original=True),
                'Tracks': lambda root: board(root, track=True), 'Tracks/v1.0': original_tracks,
                'Puzzle': puzzle, 'Newton': newton, 'Domino-Board/Originals': studies}
    verified = set()
    for name in sys.argv[1:] or builders:
        design = name.removeprefix('Magnets-')
        source = PROJECTS / (design + '/v1.0' if design in ('Juggleboard', 'Tracks') else name)
        if source not in verified:
            check(source)
            verified.add(source)
        builders[name](PROJECTS / name)
