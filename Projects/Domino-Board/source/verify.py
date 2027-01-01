import math
from pathlib import Path
import cadquery as cq

from build import row,assembly,parts,N,root,step,rail_c,span,sideplay,gap,bore,ear,card_t,body,disc_t,od,disc_in,disc_c,rail_in,rail_out,overlap,engagement,th,fit,bit,along,orient,move,tilt,xs,z0
from itertools import combinations
from math import degrees
def validate(filename,n,expected=None):
    # Local R04 rebuilds go in source, packaged models live one level up.
    path=root/filename
    imported=cq.importers.importStep(str(path if path.is_file() else root.parent/"R05"/filename)).val()
    solids=imported.Solids()
    assert len(solids)==n
    assert imported.isValid()
    vol=sum(s.Volume() for s in solids)
    if expected:
        assert abs(sum(parts[key].Volume() for name,key,color,loc in expected)-vol)<.01
    print(filename,len(solids),'solids',round(vol,2),'cubic mm')
def check_joints():
    trial=assembly(True,[N-1])
    items=[(name,parts[key].located(loc)) for name,key,color,loc in trial]
    boxes=[p.BoundingBox() for name,p in items]
    tested=set()
    for i,j in combinations(range(len(items)),2):
        a,b=boxes[i],boxes[j]
        if any(min(getattr(a,k+'max'),getattr(b,k+'max'))-max(getattr(a,k+'min'),getattr(b,k+'min'))<.00001 for k in 'xyz'): continue
        n,s=items[i];m,t=items[j]
        key=(n.split('_')[0],m.split('_')[0])
        if key in tested and 'Card' not in key: continue
        vol=s.intersect(t).Volume()
        assert vol<.0001,(n,m,vol)
        tested.add(key)
    print('Joint pairs',sorted(tested))
def validate_step():
    validate('Single_lane.step',53,assembly(True,[N-1]))
    validate('Domino.step',233,assembly())
    validate('Disc.step',1)
def validate_fit():
    rim=od/2-bit/2-math.hypot((card_t+fit)/2-bit/math.sqrt(8),(ear+fit)/2-bit/math.sqrt(8))
    print('Minimum rim at cutter relief',rim)
    assert gap>0 and rim>1 and span+sideplay<step/2
    assert (bore-od)/2==gap
    for i in range(201):
        y=sideplay*(i/100-1)
        assert overlap(y)>=engagement-1e-8
        assert disc_in+y>body/2+sideplay
    print('Overlap at -1, 0, +1', [overlap(y) for y in (-sideplay,0,sideplay)])
    print('Gap with card and neighbour moving toward each other',disc_in-body/2-2*sideplay)
    print('Minimum gap between neighbouring lanes',step-2*(span+sideplay))
    print('End angles', [round(degrees(t),2) for t in row.pose(0)])
    check_joints()
def validate_support():
    from build import longstrip,endstrip,trialstrip,lower,upper,end5,end1,base5,base1,cord,stand_h,seat_at,tabdepth
    for part,number in [(lower,8),(upper,2),(end5,6),(end1,2)]:
        loop=part.loops[0]
        arcs=[(x,y,X,Y) for (x,y,u),(X,Y,_) in zip(loop,loop[1:]+loop[:1]) if abs(u)==1 and abs(math.hypot(X-x,Y-y)-4)<1e-6]
        assert len(arcs)==number,(part.name,arcs)
        print(part.name,'R2 seats',len(arcs))
    for single,counts in [(True,12),(False,56)]:
        solids=assembly(single)
        placed=[(k,parts[k].located(loc)) for n,k,c,loc in solids]
        rings=[part for k,part in placed if k=='Ring']
        assert len(rings)==counts
        frames=[part for k,part in placed if 'Border' in k]
        assert len(frames)==4 and all(abs(f.BoundingBox().zmin+stand_h)<1e-4 for f in frames)
        tabs=[part for k,part in placed if k.startswith('Stop') or k=='Rail']
        assert all(abs(s.BoundingBox().zmin+12)<1e-4 for s in tabs)
        assert all(r.BoundingBox().zmin>-12 for r in rings)
        print('Rings',len(rings),'support clearance',stand_h-(tabdepth-th))
        def boxgap(a,b):
            return sum(max(0,getattr(a,k+'min')-getattr(b,k+'max'),getattr(b,k+'min')-getattr(a,k+'max'))**2 for k in 'xyz')**.5
        boxes=[r.BoundingBox() for r in rings]
        supports=[r.BoundingBox() for r in frames]
        clearance=min(boxgap(a,b) for a,b in combinations(boxes,2))
        edge=min(boxgap(a,b) for a in boxes for b in supports)
        print('Ring to ring, ring to border',clearance,edge)
        assert clearance>.85 and edge>2.35
        for box,f in zip(supports,frames):
            for b in tabs:
                if boxgap(box,b.BoundingBox())==0: assert f.intersect(b).Volume()<1e-6

def validate_cards():
    # Test the nearly horizontal pair at opposing axial limits in both directions.
    for phase in (0,N-1):
        angles=row.pose(phase)
        i,j=(N-1,N-2) if phase==0 else (0,1)
        for side in (-1,1):
            card=parts['Card'].located(move(xs[i],side*sideplay,z0)*tilt(angles[i])*move(-card_t/2,0,0)*orient)
            # Shift the neighbour in the opposite direction. Its disc must clear the card.
            disc=parts['Disc'].located(move(xs[j],side*(disc_c-sideplay)+disc_t/2,z0)*tilt(angles[j])*along)
            d=card.distance(disc)
            print('Closest disc to adjacent card',phase,side,d)
            assert d>.499

def validate_hinge(rail,cap,end,card,disc):
    from magnetic import (AXIS,COVER,EAR,RAIL_C,DISC_C,SEAT_R,DISC_R,WINDOW,
                          DROP,MOTION,THICK,SPAN,WIDTH)
    from profiles import wire
    from build import tabdepth
    assert (AXIS,COVER,SEAT_R,DISC_R,EAR)==(30,30,20,19.5,14)
    assert card.depth==disc.depth==2*MOTION.a==THICK
    # Measure remaining stock from actual cut edges, including cutter reliefs.
    for part,side in [(rail,-1),(cap,1)]:
        edges=wire(part.loops[0]).Edges()
        seats=[e for e in edges if e.geomType()=='CIRCLE' and math.isclose(e.radius(),SEAT_R)]
        assert len(seats)==N
        backs=[e for e in edges if side*(e.Center().y-AXIS)>1 and e not in seats]
        web=min(seat.distance(e) for seat in seats for e in backs)
        print(part.name,'minimum wood behind bearing',web)
        assert web>=10-1e-6
    frame=wire(end.loops[0])
    wall=min(wire(loop).distance(frame) for loop in end.loops[1:3])
    rim=wire(disc.loops[0]).distance(wire(disc.loops[1]))
    print('End panel opening margin',wall,'disc rim',rim)
    assert min(wall,rim)>=10
    # The lower tongue accommodates the drop. The upper one carries the lip.
    relief=bit/2*(1-1/math.sqrt(2))
    lower=WINDOW[1]/2-DROP-relief
    upper=WINDOW[1]/2-relief
    lip=tabdepth-THICK-fit/2-relief
    print('Lower and upper tongue thickness, lip width', lower,upper,lip)
    assert min(lower,upper,lip)>=10
    assert 2*(SPAN+sideplay)<WIDTH
    assert math.isclose(DISC_C-disc_t/2-(RAIL_C-THICK/2),1.5)
    for phase in (0,N-1):
        angles=MOTION.pose(phase)
        i,j=(N-1,N-2) if phase==0 else (0,1)
        for side in (-1,1):
            plate=card.solid.located(move(xs[i],side*sideplay,AXIS)*tilt(angles[i])*move(-MOTION.a,0,0)*orient)
            hub=disc.solid.located(move(xs[j],side*(DISC_C-sideplay)+disc_t/2,AXIS)*tilt(angles[j])*along)
            assert plate.distance(hub)>.499

def validate_caps(rail,cap,upper,shapes):
    from magnetic import AXIS, CAP_TRAVEL, LEAVES, LEAF_GAP, LEAF_HEIGHT, THICK
    from profiles import wire
    assert tuple(LEAVES.values())==(204,480,756)
    for x in LEAVES.values():
        zone=cq.Solid.makeBox(40,22,THICK,(x-20,AXIS,0))
        leaf=rail.solid.intersect(zone)
        box=leaf.BoundingBox()
        assert math.isclose(box.xlen,34,abs_tol=1e-5)
        assert math.isclose(box.ylen,LEAF_HEIGHT,abs_tol=1e-5)
        assert cap.solid.BoundingBox().ymax-box.ymax-LEAF_GAP>=10
        assert leaf.intersect(cap.solid.translate((0,.14,0))).Volume()<1e-6
        assert leaf.intersect(cap.solid.translate((0,.25,0))).Volume()>4
    # Sweep the full cap across the discs with the end panels still off.
    # Local +Z points towards negative Y on both rails.
    sweep=cq.Solid.extrudeLinear(wire(cap.loops[0]),[],(0,0,THICK+CAP_TRAVEL))
    for _,key,_,loc in upper:
        if key!='MountCap':
            continue
        travel=sweep.located(loc)
        if loc.toTuple()[0][1]>0:
            travel=travel.translate((0,CAP_TRAVEL,0))
        for label,part,_,pose in upper:
            if part in ('MountStop','MountCap'):
                continue
            target=shapes[part].located(pose)
            if part=='MountRail':
                assert travel.intersect(target).Volume()<1e-5,label
            else:
                assert travel.distance(target)>(.49 if part=='MountDisc' else .99),label
    print('Both caps clear the seated cards and discs. All three leaves catch a lift.')


def validate_magnetic():
    """Measure the exported R05 parts and check all three joins against Tracks v2."""
    import json
    import ezdxf
    from magnetic import PROJECT, SRC, DXF, WIDTH, LENGTH, bottom_mortises, assembly as base_assembly, sheets

    model = cq.importers.importStep(str(PROJECT/'Magnetic_base.step')).val()
    solids = model.Solids()
    assert model.isValid() and len(solids) == 37
    bb = model.BoundingBox()
    assert all(math.isclose(a,b,abs_tol=1e-5) for a,b in
               zip((bb.xlen,bb.ylen,bb.zmin,bb.zmax), (960,120,-2.75,36)))
    generated, items = base_assembly(list(sheets()))
    def dims(s):
        box = s.BoundingBox()
        return tuple(round(v,5) for v in (box.xmin,box.ymin,box.zmin,box.xmax,box.ymax,box.zmax,s.Volume()))
    def dimensions(shapes):
        return sorted(dims(solid) for shape in shapes for solid in shape.Solids())
    assert sorted(map(dims,solids)) == dimensions(generated[k].located(loc) for _,k,_,loc in items)
    for z in (0,12,24):
        sections = [s for s in solids if dims(s)[:6]==(0,-WIDTH/2,z,LENGTH,WIDTH/2,z+12)]
        assert len(sections)==1
    magnets = [s for s in solids if math.isclose(s.Volume(),2000)]
    bars = [s for s in solids if math.isclose(s.Volume(),1500)]
    assert len(magnets)==len(bars)==10
    middle = next(s for s in solids if dims(s)[:6]==(0,-60,12,960,60,24))
    for magnet in magnets:
        centre=magnet.Center()
        bar=min(bars,key=lambda p:(p.Center()-centre).Length)
        assert abs(centre.z-bb.zmin-20.75)<1e-6
        assert math.isclose(bar.Center().z,18)
        assert math.isclose(magnet.distance(bar),.2,abs_tol=1e-5)
        assert math.isclose(magnet.distance(middle),.2,abs_tol=1e-5)
        assert bar.distance(middle)<1e-5
        # Both ends of the bar must engage the wooden shoulders under outward pull.
        outward=(centre-bar.Center()).normalized()
        # Check the allowance behind every strip in its own orientation.
        assert bar.translate(outward.multiply(-.8)).intersect(middle).Volume()<1e-5
        assert bar.translate(outward.multiply(-.9)).intersect(middle).Volume()>1
        pressed=bar.translate(outward.multiply(.1))
        assert pressed.intersect(middle).Volume()>21
        assert math.isclose(min(centre.x,960-centre.x,60-abs(centre.y)),8.2,abs_tol=1e-5)
    print('Ten N45 blocks, 0.2 mm bond and edge allowances, both steel wings seated')
    # Contact is allowed, but no positive-volume intersections.
    for a,b in combinations(solids,2):
        u,v = a.BoundingBox(), b.BoundingBox()
        if all(min(getattr(u,k+'max'),getattr(v,k+'max')) >
               max(getattr(u,k+'min'),getattr(v,k+'min'))+1e-5 for k in 'xyz'):
            assert a.intersect(b).Volume()<1e-5, (dims(a),dims(b))

    for name,n in [('Top_12mm',13),('Middle_12mm',19),('Bottom_12mm',13),('Casing_12mm',16),
                   ('Cards_12mm',10),('Discs_12mm',40),('Ginkgo_Test_12mm',6)]:
        doc = ezdxf.readfile(DXF/f'R05_{name}.dxf')
        assert doc.units==4 and not doc.audit().has_errors
        assert len(doc.modelspace())==n and all(e.closed for e in doc.modelspace())
    nested = ezdxf.readfile(DXF/'R05_Single_Sheet_12mm.dxf')
    assert nested.units==4 and not nested.audit().has_errors
    layout = nested.modelspace()
    assert len(layout)==111 and all(e.closed for e in layout)
    assert len(layout.query('LWPOLYLINE[layer=="Outside"]'))==41
    assert len(layout.query('LWPOLYLINE[layer=="Inside"]'))==70
    bottom = ezdxf.readfile(DXF/'R05_Bottom_12mm.dxf').modelspace()
    for e,nested_e,loop in zip(list(bottom)[-6:],list(layout)[7:13],bottom_mortises(),strict=True):
        assert e.dxf.layer==nested_e.dxf.layer=='Inside'
        points=[(10+WIDTH-y,x-10,b) for x,y,b in nested_e.get_points('xyb')]
        assert all(math.dist(a,b)<1e-6 for a,b in zip(points,loop,strict=True))
        assert all(math.dist(a,b)<1e-6 for a,b in zip(e.get_points("xyb"),loop,strict=True))
    def pads(path):
        circles = ezdxf.readfile(path).modelspace().query('CIRCLE')
        return sorted((round(e.dxf.center.x,5), round(e.dxf.center.y,5), e.dxf.radius) for e in circles)
    feet = pads(DXF/'R05_Underside_Feet_2mm.dxf')
    assert len(feet)==8 and all(r==8.2 for _,_,r in feet)
    assert all(math.isclose(s.BoundingBox().zmax,2) for s in solids if s.BoundingBox().zmin<-.1)
    # The Track reference travels with the ZIP. In the repository compare the foot DXF too.
    ref = SRC/'track.json'
    if not ref.is_file():
        ref = SRC.parents[1]/'Magnets-Tracks/view.json'
        assert feet==pads(ref.parent/'Curved/Underside-Feet-2mm.dxf')
    track = json.loads(ref.read_bytes())['models']['single']
    base = json.loads((SRC/'magnetic.json').read_bytes())['magnetic']
    def pose(mat,dx=0):
        return tuple(round(a,5) for a in (mat[0][3]+dx, mat[1][3], mat[2][3], mat[0][1], mat[1][1]))
    a = sorted(pose(m) for _,k,_,m in base if k=='Magnet')
    b = sorted(pose(m,480) for k,_,m,*_ in track if k=='Magnet')
    assert len(a)==len(b)==10
    assert [s[:3] for s in a] == sorted(tuple(round(v,5) for v in s.Center().toTuple()) for s in magnets)
    assert a == b
    assert sorted(pose(m,480) for k,_,m,*_ in track if k=='Backer') == sorted(
        pose(m) for _,k,_,m in base if k=='Backer')
    for other in (b,a):
        for dx,dy,expected in [(0,120,4),(480,120,2),(960,0,1)]:
            spacing=10 + 6.4
            pairs=[(u,v) for u in a for v in other if math.isclose(
                math.dist(u[:3],(v[0]+dx,v[1]+dy,v[2])),spacing)]
            assert len(pairs)==expected
            for u,v in pairs:
                assert u[3:]==v[3:] and abs(u[3 if dy==0 else 4])==1
                assert (u[0]==v[0]+dx if dy else u[1]==v[1])
            print(f'10 mm partner at {dx}, {dy} mm: {expected} pairs')
    print('Magnetic_base.step: 37 solids, 20.75 mm magnet height before compression')
    from magnetic import (casing, mechanism, locking_key, MOTION, THICK, DROP, KEY_TRAVEL,
                          KEY_Z, KEY_THICK, KEY_TIP, RISE, RAMP, MOUTH, BEARING,
                          moving_parts, AXIS, RAIL_C, SEAT_R, DISC_R)
    import build as frame
    rail, cap, end = casing()
    card,disc=moving_parts()
    validate_hinge(rail,cap,end,card,disc)
    shapes = dict(parts, **generated, MountRail=rail.solid, MountCap=cap.solid, MountStop=end.solid,
                  MountCard=card.solid, MountDisc=disc.solid)
    full = cq.importers.importStep(str(PROJECT/'Domino_R05.step')).val()
    assert full.isValid() and len(full.Solids())==73
    upper = mechanism((N-1)/2)
    assert all(k!='Ring' for _,k,_,_ in upper)
    assert sum(k=='Key' for _,k,_,_ in items+upper)==2
    validate_caps(rail,cap,upper,shapes)
    expected=[shapes[k].located(loc) for _,k,_,loc in items+upper]
    for exported, source in zip(sorted(map(dims,full.Solids())),dimensions(expected)):
        assert all(abs(a-b)<.0001 for a,b in zip(exported,source)),(exported,source)
    # Check assembled parts, including the tab walls, keys and feet in the openings.
    placed = [(label,s,s.BoundingBox()) for (label,*_),s in zip(items+upper,expected)]
    for (name,a,u),(other,b,v) in combinations(placed,2):
        if all(min(getattr(u,k+'max'),getattr(v,k+'max')) >
               max(getattr(u,k+'min'),getattr(v,k+'min'))+1e-5 for k in 'xyz'):
            assert a.intersect(b).Volume()<1e-5, (name,other)
    # Assemble above the deck with the cards leaning towards the centre.
    # Sweep the actual end profile from clear of the tips to its shoulder.
    from profiles import wire
    sweep = cq.Solid.extrudeLinear(wire(end.loops[0]), [wire(h) for h in end.loops[1:]],
                                   (0,0,THICK+frame.tabdepth+2))
    caps = [s for name,s,_ in placed if name.startswith('Cap')]
    assert len(caps)==2
    for name,panel,box in placed:
        if not name.startswith('Stop'):
            continue
        direction = -1 if box.xmin < frame.L/2 else 1
        x = box.xmin - (frame.tabdepth+2 if direction<0 else 0)
        slide = sweep.located(move(x,0,3*THICK+DROP)*orient)
        # Sample the drop at half-height as well.
        drop_poses = [panel.translate((0,0,z)) for z in (0,DROP/2,DROP)]
        for other,s,bb in placed:
            if other==name or bb.zmax<=3*THICK or bb.xmin>box.xmax or bb.xmax<box.xmin:
                continue
            assert slide.distance(s)>.12, (name,other,'slide')
            assert all(p.distance(s)>.12 for p in drop_poses), (name,other,'drop')
        # A horizontal pull must foul both hooks until the panel is lifted.
        pulled = panel.translate((direction,0,0))
        for hook in caps:
            assert pulled.intersect(hook).Volume()>1, (name,'missing catch')
            assert pulled.translate((0,0,DROP-1)).intersect(hook).Volume()>1
    print('Both end panels slide on 6 mm high, drop into place and catch both cap hooks')
    # Check insertion with the sliders fully retracted. Include the entire
    # volume traversed by each tab, filling its window or hook for this test.
    from magnetic import RAIL_TABS, END_TABS, HOOK_DEPTH, LOCATOR_DEPTH
    bottom, middle, top = expected[:3]
    rails = [s for label,s,_ in placed if label.startswith("Rail")]
    stops = [s for label,s,_ in placed if label.startswith("Stop")]
    assert len(rails)==len(stops)==2
    assert all(math.isclose(s.BoundingBox().zmin,0,abs_tol=1e-6) for s in rails+stops)
    tabs = []
    for x,y,w,d in ([(x,y,frame.tabwidth,THICK) for x in RAIL_TABS for y in (-RAIL_C,RAIL_C)]
                    + [(x,0,THICK,frame.tabwidth) for x in END_TABS]):
        depth = LOCATOR_DEPTH if x==LENGTH/2 else HOOK_DEPTH
        tab = cq.Solid.makeBox(w,d,depth,(x-w/2,y-d/2,3*THICK-depth))
        tabs.append(tab)
        assert math.isclose(tab.distance(top),fit/2,abs_tol=1e-5)
        assert tab.distance(middle)>.12
        assert tab.distance(bottom)>.12
        corner = (x-w/2,y-d/2,0)
        probe = cq.Solid.makeBox(w,d,THICK,corner)
        if depth==LOCATOR_DEPTH:
            assert math.isclose(bottom.intersect(probe).Volume(),w*d*THICK,abs_tol=1e-5)
            assert math.isclose(tab.distance(probe),2)
        else:
            assert bottom.intersect(probe).Volume()<1e-5
            # The tenon fills its footprint right down to the underside.
            face = cq.Solid.makeBox(w,d,1,corner)
            assert math.isclose(sum(s.intersect(face).Volume() for s in rails+stops),w*d,abs_tol=1e-5)
    # The T widens towards its head. Extending its back edge by the travel
    # and filling the finger hole gives the envelope of the complete stroke.
    stroke = cq.Solid.extrudeLinear(wire(locking_key(KEY_TRAVEL).loops[0]),[],(0,0,KEY_THICK))
    for (name,k,_,loc),key in zip(items,expected):
        if k!='Key':
            continue
        box=key.BoundingBox()
        direction=1 if box.xmin<LENGTH/2 else -1
        assert math.isclose(min(box.xmin,LENGTH-box.xmax),KEY_TIP)
        assert math.isclose(box.zmin,KEY_Z) and math.isclose(box.zmax,KEY_Z+KEY_THICK)
        opened=key.translate((direction*KEY_TRAVEL,0,0))
        assert all(opened.distance(tab)>1.99 for tab in tabs)
        sweep=stroke.located(loc)
        for label,s,bb in placed:
            if label!=name and bb.zmin<box.zmax and bb.zmax>box.zmin:
                assert sweep.intersect(s).Volume()<1e-5,(name,label)
        # Both ends of the guide stop overtravel, and neither face lets the key out.
        for pose,sign in [(key,-direction),(opened,direction)]:
            assert pose.translate((sign,0,0)).intersect(middle).Volume()>1
            for z,sheet in [(-1,bottom),(1,top)]:
                assert pose.translate((0,0,z)).intersect(sheet).Volume()>1000
        stop=min(stops,key=lambda s:abs(s.Center().x-box.center.x))
        for panel in [*rails,stop]:
            assert key.intersect(panel.translate((0,0,1))).Volume()>50
        for rail in rails:
            for along,height in [(1,RISE*(1-1/RAMP)),(RAMP+2,0)]:
                station=MOUTH-along
                probe=cq.Vertex.makeVertex(station if direction>0 else LENGTH-station,rail.Center().y,BEARING)
                assert abs(probe.distance(rail)-height)<.002
    from magnetic import POCKET_END, HEAD_START
    assert math.isclose(KEY_TIP-POCKET_END,3.8)
    assert frame.inset-KEY_TIP==4 and MOUTH-HEAD_START==19
    print('Both sliders travel 21 mm and engage both rails and the end panel')
    MOTION.check()
    # Bound the swept lower corner even between angle samples. Allow the
    # disc to settle by the full radial clearance in the bearing.
    clearance=AXIS-math.hypot(MOTION.a,MOTION.b)-(SEAT_R-DISC_R)
    print('Minimum card clearance including bearing play',clearance)
    assert clearance>=2
    inset=frame.L
    for i in range(201):
        angles=MOTION.pose((N-1)*i/200)
        for j,t in enumerate(angles):
            for x,z in MOTION.corners(j,t):
                x+=frame.start
                inset=min(inset,x,frame.L-x)
                assert z+AXIS>=clearance, 'Card hits deck'
    assert inset>.5
    print('Domino_R05.step: 73 solids. Minimum end inset',round(inset,3),'mm')


def validate_open_sockets(g,shapes,drawings):
    """Check the through-cuts as exported, including a vertical release."""
    from shapely.affinity import translate
    from shapely.geometry import box, Point
    bottom,middle,top=(drawings[name] for name in ('Bottom','Middle','Top'))
    # All three sheets share the same body datum.
    assert math.dist(middle[0].bounds,(-6,0,120,960))<1e-6
    assert bottom[0].equals_exact(middle[0],1e-6)
    assert math.dist(top[0].bounds,(0,0,120,960))<1e-6
    assert g.STATIONS==(72,312,552,792)
    for y in g.STATIONS:
        # The two profiles meet at the glue line. Only the top is relieved.
        tab=(-5.9,y)
        for z in (.01,6,11.99):
            assert shapes['Bottom'].isInside((*tab,z))
        for z,inside in ((.01,True),(11.4,True),(11.6,False)):
            assert shapes['Middle'].isInside((*tab,z))==inside
        assert not shapes['Top'].isInside((*tab,6))
        for key in ('Bottom','Middle','Top'):
            assert shapes[key].isInside((113.6,y,6))==(key=='Top')
            assert shapes[key].isInside((113.4,y,6))
        window=box(110,y-10,120,y+10)
        opening=window.difference(middle[0])
        assert opening.symmetric_difference(window.difference(bottom[0])).area<1.e-6
        assert min(opening.distance(h) for h in middle[1:])>10
        # Exclude the straight edge at X=0, including DXF round-off.
        nose=bottom[0].intersection(box(-7,y-10,-1e-6,y+10))
        assert nose.area>50
        for profile in (opening,nose):
            assert min(profile.distance(Point(p))-g.base.PAD_R for p in g.base.FEET)>10
    for offset in range(-720,721,240):
        # The neighbouring socket wall moves upwards past the stationary
        # tab. Neither its middle nor its bottom profile may cross the tab.
        for receiver in (middle,bottom):
            shifted=translate(receiver[0],-120,offset)
            assert middle[0].intersection(shifted).area<1.e-6
        matches=set(g.STATIONS)&{x+offset for x in g.STATIONS}
        assert len(matches)==4-abs(offset)//240
    for travel in (.50,.55):
        overlap=middle[0].intersection(translate(middle[0],-120,travel)).area
        assert (overlap>1.e-5)==(travel>.50)
    print('R06 four locating tabs, open floors, offsets and registration verified')


def validate_dock(g,shapes,placed,drawings):
    import ezdxf
    from ezdxf.path import make_path
    from shapely.geometry import Polygon
    from profiles import rect
    dock=g.dock
    cover=list(ezdxf.readfile(g.BASE_DXF/"R06_Cover_1mm.dxf").modelspace())
    edge,*holes=drawings["Cover"]
    assert edge.equals_exact(drawings["Top"][0],1e-6)
    assert all(a.equals_exact(b,1e-6) for a,b in zip(holes[:5],drawings["Middle"][-5:]))
    # Check the whole T cut, including the corners of each steel backing slot.
    face=Polygon(edge.exterior,[h.exterior for h in holes])
    assert face.is_valid and all(face.contains(h) for h in drawings["Middle"][1:11])
    # Compare both rows with the base feet in DXF coordinates.
    seats={(dock.CENTRE-y,x) for x,y in dock.PADS}
    assert seats=={(x,y) for x in (14,106) for y in (40,408,648,920)}
    assert seats.intersection(g.base.FEET)=={(x,y) for x in (14,106) for y in (40,920)}
    mortises=[]
    for key,face,depth,loops in dock.POCKETS:
        doc=ezdxf.readfile(g.directory(key)/f"R06_{key}_{face}_{depth:g}mm.dxf")
        assert doc.units==4 and not doc.audit().has_errors
        assert len(doc.modelspace())==len(loops)
        for i,(e,loop) in enumerate(zip(doc.modelspace(),loops)):
            assert e.closed and e.dxf.layer==f"Pocket_{depth:g}mm"
            assert len(e)==len(loop)
            assert all(math.dist(a,b)<1e-6 for a,b in zip(e.get_points("xyb"),loop))
            if key in ("Top","Middle"):
                # Check the whole milled footprint against the edge, sockets,
                # magnet pockets and casing mortises, including cutter reliefs.
                pocket=Polygon([p.xy for p in make_path(e).flattening(.002,12)])
                if key=="Middle":
                    # Compare arc bulges directly, before adaptive flattening.
                    opening=cover[6+i]
                    assert len(opening)==len(loop)
                    assert all(math.dist(a,b)<1e-6 for a,b in zip(opening.get_points("xyb"),loop))
                edge,*holes=drawings[key]
                if key=="Top":
                    holes.extend(mortises)
                    if face=="Upper":
                        assert depth==9
                        mortises.append(pocket)
                assert edge.contains(pocket) and edge.exterior.distance(pocket)>=4.99
                clearance=min(h.distance(pocket) for h in holes)
                assert clearance>=(11.99 if key=="Middle" else 4.99)
    # Probe the deck and the assembled tenons either side of the floor and tip.
    assert len(mortises)==8
    for pocket in mortises:
        u,v=pocket.centroid.coords[0]
        top=shapes["Top"]
        assert top.isInside((u,v,2.99)) and not top.isInside((u,v,3.01))
        walls=[s for k,s in placed if k in ("MountRail","MountStop")]
        def tab_at(z):
            return any(s.isInside((v,60-u,dock.BASE_HEIGHT+z)) for s in walls)
        assert not tab_at(3.99) and tab_at(4.01)
    print("Eight blind joints verified: 3 mm floor, 1 mm clearance, 8 mm engagement")
    solids=dict(placed)
    middle,deck,skin=solids["Middle"],solids["Top"],solids["Cover"]
    assert all(skin.isInside((x,-57,24.5)) for x in g.STATIONS)
    clips=[s for k,s in placed if k=="Clip"]
    assert len(clips)==4
    for key,s in placed:
        if key in ("Magnet","Backer"):
            x,y,z=s.Center().toTuple()
            assert math.isclose(z,18) and skin.isInside((x,y,24.5))
            for z in (12.01,18,23.99):
                assert not middle.isInside((x,y,z))
        if key=="Grip":
            x,y,z=s.Center().toTuple()
            sweep=dock.band(rect(x-8,y-8,16+dock.TRAVEL,16,7.99),z-g.base.PAD_H/2,g.base.PAD_H)
            assert min(sweep.distance(middle),sweep.distance(skin))>.7
    for dx,dz in [(14,20),(14,12),(14,4),(14,0),(7,0),(0,0)]:
        panel=deck.translate((dx,0,dz))
        for clip in clips:
            assert panel.distance(clip)>.24999
    for dx in (0,.1,.2,.3,.4,.5,1,2,3,4,5,6,14):
        reach=min(dock.BALL_R,max(0,dock.HOLE_R-dx))
        height=min(dock.EXPOSURE,dock.BALL_R-math.sqrt(dock.BALL_R**2-reach**2))
        ball=solids["Ball"].translate((0,0,height-dock.EXPOSURE))
        assert ball.intersect(deck.translate((dx,0,0))).Volume()<1.e-5
    clear=min(g.AXIS+z-1.25 for i in range(201) for j,t in enumerate(g.MOTION.pose(9*i/200))
              for _,z in g.MOTION.corners(j,t))
    assert clear>19
    print("R06 covered pockets, Z hooks, swept feet and catch passed. Card clearance",clear)


def validate_registration():
    """Read both setups back and compare the flipped cuts with the part DXFs."""
    import ezdxf
    from ezdxf.path import make_path
    from shapely.affinity import affine_transform, translate
    from shapely.geometry import Polygon, Point, box
    import glued as g
    import registration as reg

    def read(path):
        doc=ezdxf.readfile(path)
        assert doc.units==4 and not doc.audit().has_errors
        return list(doc.modelspace())

    def geometry(e):
        if e.dxftype()=="CIRCLE":
            return Point(e.dxf.center.xy).buffer(e.dxf.radius,quad_segs=96)
        assert e.dxftype()=="LWPOLYLINE" and e.closed
        p=Polygon([v.xy for v in make_path(e).flattening(.002,12)])
        assert p.is_valid
        return p

    def same(group,reference):
        assert len(group)==len(reference),(len(group),len(reference))
        for p,q in zip(group,reference):
            assert p.hausdorff_distance(q)<.005,(p.bounds,q.bounds)

    cover=read(g.BASE_DXF/"R06_Cover_1mm.dxf")
    fixture=read(g.BASE_DXF/"Registration/R06_Cover_1mm.dxf")
    same([geometry(e) for e in fixture[2:]],[translate(geometry(e),20,20) for e in cover])
    same([geometry(e) for e in fixture[:2]],[Point(80,y).buffer(3,quad_segs=96) for y in (10,990)])
    for job in [reg.TEST,*reg.STRIPS,reg.SHEET,reg.LANE]:
        full=job.horizontal
        directory=g.COMBINED if job==reg.SHEET else g.directory(job.name)
        width,height=job.width,job.height
        blank=box(0,0,width,height)
        reflection=[1,0,0,-1,0,height] if full else [-1,0,0,1,width,0]
        a=read(job.path(directory/"Registration","A"))
        b=read(job.path(directory/"Registration","B"))
        def cuts(face,layer):
            return [geometry(e) for e in face if e.dxf.layer==layer]
        def flipped(layer):
            return [affine_transform(p,reflection) for p in cuts(a,layer)]
        assert all(e.dxf.layer in reg.A_LAYERS for e in a)
        assert all(e.dxf.layer in reg.B_LAYERS for e in b)
        assert all(blank.contains(geometry(e)) for e in a+b)
        pins=flipped("Pins_6mm")
        pilots=flipped("Check_through_4mm")
        checks=cuts(b,"Check_1mm")
        assert len(pins)==len(checks)==len(pilots)==2
        expected=[(10,height/2),(990,height/2)] if full else [(80,10),(80,height-10)]
        same(pins,[Point(p).buffer(3,quad_segs=96) for p in expected])
        for pilot,counter in zip(pilots,checks):
            assert pilot.centroid.distance(counter.centroid)<1e-6
            assert abs(pilot.bounds[2]-pilot.bounds[0]-4)<1e-6
            assert abs(counter.bounds[2]-counter.bounds[0]-10)<1e-6
        marks=pins+checks
        for p,q in combinations(marks,2):
            assert p.distance(q)>3.175
        if job.name=="Test":
            assert len(a)==4 and len(b)==2
            continue
        profiles=[e for e in b if e.dxf.layer in ("Outside","Inside")]
        original=read(directory/("R06_Single_Sheet_12mm.dxf" if job==reg.SHEET else f"R06_{job.name}_12mm.dxf"))
        assert [e.dxf.layer for e in profiles]==[e.dxf.layer for e in original]
        same([geometry(e) for e in profiles],
             [translate(geometry(e),10 if full else 20,0 if full else 20) for e in original])
        # Each pin and check hole stays outside the part plus the entire
        # swept width of a 3.175 mm cutter on an external profile.
        clearance=min(mark.distance(p) for mark in marks for p in cuts(b,"Outside"))
        assert clearance>3.175
        def placed(key,p):
            if full:
                return affine_transform(p,[0,1,-1,0,20,127 if job==reg.LANE else dict(Bottom=127,Middle=260,Top=393)[key]])
            return translate(p,20,20)
        feet=[]
        for key,drawing in [("Bottom","Underside_Feet_2mm"),("Top","Top_Underside_2mm")]:
            if job==reg.SHEET or job.name==key or (job==reg.LANE and key=="Top"):
                feet.extend(placed(key,geometry(e)) for e in read(g.directory(key)/f"R06_{drawing}.dxf"))
        same(flipped("Pocket_2mm"),feet)
        for key,layer in [("Bottom","1.1"),("Bottom","7"),("Middle","3.5"),("Top","9")]:
            expected=[]
            if job==reg.SHEET or job.name==key or (job==reg.LANE and key=="Top"):
                expected=[placed(key,geometry(e)) for e in read(g.directory(key)/f"R06_{key}_Upper_{layer}mm.dxf")]
            same(cuts(b,f"Pocket_{layer}mm"),expected)
        skim=cuts(b,"Skim_0.5mm")
        assert len(skim)==(4 if job==reg.SHEET else 0)
        if job==reg.SHEET:
            same(skim,[placed("Middle",geometry(e)) for e in read(g.BASE_DXF/"R06_Middle_Tab_Skim_0.5mm.dxf")])
            middle=cuts(b,"Outside")[1]
            noses=middle.difference(placed("Middle",box(0,0,120,960)))
            for area in skim:
                assert area.intersection(middle).area>50
                assert area.intersection(middle).difference(noses).area<1e-6
                noses=noses.difference(area)
            assert noses.area<1e-6
        print(job.name,"registration verified, waste hole to outline",round(clearance,3),"mm")


def validate_glued():
    """R06 full-depth bearings, glued frame, end stops and motion."""
    import ezdxf
    from ezdxf.path import make_path
    from shapely.geometry import Polygon
    import glued as g
    from profiles import wire
    shapes,base,stock,cuts=g.model()
    rail,end,cheek,card,disc=cuts
    import json
    comparison=g.bearing_comparison(card,disc)
    assert json.loads((g.SRC/"glued.json").read_bytes())["bearing"]==comparison
    assert comparison["overlap"]==10.5
    for sample in comparison["rows"]:
        assert sample["rim"]>3
        assert math.isclose(sample["diameter"]/2-sample["rim"],9.4012,abs_tol=.001)
    assert len(base)==47 and not {'Key','MountCap'} & shapes.keys()
    drawings={}
    for name,n in [('Bottom',1),('Middle',16),('Top',6),('Casing',26),
                   ('Cards',10),('Discs',40),('Single_Sheet',99),('Lane',82),('Underside_Feet',8),('Cover',14)]:
        depth={'Underside_Feet':2,'Cover':1}.get(name,12)
        doc=ezdxf.readfile(g.directory(name)/f'R06_{name}_{depth}mm.dxf')
        assert doc.units==4 and not doc.audit().has_errors
        assert len(doc.modelspace())==n
        if depth==12:
            assert all(e.closed for e in doc.modelspace())
        if name in ('Bottom','Middle','Top','Cover'):
            assert all(e.closed for e in doc.modelspace())
            drawings[name]=[Polygon([p.xy for p in make_path(e).flattening(.002,12)])
                            for e in doc.modelspace()]
        if name in ('Single_Sheet','Lane'):
            outlines=[Polygon([p.xy for p in make_path(e).flattening(.002,12)])
                      for e in doc.modelspace() if e.dxf.layer=='Outside']
            assert len(outlines)==(37 if name=="Lane" else 39)
            assert min(a.distance(b) for a,b in combinations(outlines,2))>=6.999
    validate_registration()
    validate_open_sockets(g,shapes,drawings)
    print('R06 drawings and both 37 and 39 part layouts passed')
    assert len(rail.loops)==N+1 and len(end.loops)==1
    for loop in rail.loops[1:]:
        assert wire(loop).distance(wire(rail.loops[0]))>=9.999
    assert math.isclose(rail.w,910) and math.isclose(end.w,96)
    # Both sockets reach the side edge. The tongue fills each opening at mid-height.
    for sign in (-1,1):
        assert not end.solid.isInside((sign*47,g.AXIS,6))
        assert end.solid.isInside((sign*47,g.AXIS+21,6))
        assert end.solid.isInside((sign*47,g.AXIS-21,6))
    assert math.isclose(cheek.w,71) and math.isclose(cheek.h,60)
    upper=g.mechanism((N-1)/2)
    def dims(s):
        bb=s.BoundingBox()
        return tuple(round(v,4) for v in (bb.xmin,bb.ymin,bb.zmin,bb.xmax,bb.ymax,bb.zmax,s.Volume()))
    placed=[(k,shapes[k].located(loc)) for _,k,_,loc in base+upper]
    fixed,solo=g.dock.split(base,upper)
    assert len(fixed)==38 and len(solo)==45
    for name,rows in [('Magnetic_base_R06',fixed),('Domino_Solo_R06',solo),('Domino_R06',base+upper)]:
        expected=[(k,shapes[k].located(loc)) for _,k,_,loc in rows]
        folder=g.BASE if rows is fixed else g.PROJECT if rows is solo else g.COMBINED
        readback=cq.importers.importStep(str(folder/(name+'.step'))).val()
        assert readback.isValid()
        assert sorted(map(dims,readback.Solids()))==sorted(dims(s) for k,s in expected)
        print(name,len(expected),'solids verified')
    assert len(placed)==83
    validate_dock(g,shapes,placed,drawings)
    boxes=[s.BoundingBox() for k,s in placed]
    for i,j in combinations(range(len(placed)),2):
        u,v=boxes[i],boxes[j]
        if all(min(getattr(u,k+'max'),getattr(v,k+'max')) >
               max(getattr(u,k+'min'),getattr(v,k+'min'))+1e-5 for k in 'xyz'):
            assert placed[i][1].intersect(placed[j][1]).Volume()<1.e-5,(placed[i][0],placed[j][0])
    # Check the four flush corners in the assembled frame.
    for key,s in placed:
        if key in ('MountStop','MountRail'):
            xmin,ymin,zmin,xmax,ymax,zmax,_=dims(s)
            assert (zmin,zmax)==(29,97)
            if key=='MountRail':
                assert (xmin,xmax)==(25,935)
                assert (ymin,ymax) in ((-48,-36),(36,48))
            else:
                assert (xmin,xmax) in ((25,37),(923,935))
                assert (ymin,ymax)==(-48,48)
        if key=='Magnet':
            assert math.isclose(s.Center().z,18)
    # Probe the finished solids just inside and outside each R6 arc. Include
    # the 12 mm of long rim carried by the end panels and the deck corners.
    assert g.ROUNDOVER==6
    def check_arc(s,centre,outward):
        for angle in (15,45,75):
            a=math.radians(angle)
            for radius,inside in ((5.95,True),(6.05,False)):
                point=(centre[0]+radius*math.cos(a)*outward[0],
                       centre[1]+radius*math.cos(a)*outward[1],
                       centre[2]+radius*math.sin(a))
                assert s.isInside(point)==inside,(centre,point)
    for key,s in placed:
        x,y,_=s.Center().toTuple()
        if key=='MountRail':
            side=1 if y>0 else -1
            check_arc(s,(480,side*42,91),(0,side))
            assert s.isInside((480,side*36.1,96.9))
        if key=='MountStop':
            sign=1 if x>480 else -1
            check_arc(s,(480+sign*449,0,91),(sign,0))
            for side in (-1,1):
                check_arc(s,(480+sign*445,side*42,91),(0,side))
        if key=='Top':
            for sign in (-1,1):
                check_arc(s,(480+sign*474,0,31),(sign,0))
                check_arc(s,(480,sign*54,31),(0,sign))
            d=math.sqrt(.5)
            check_arc(s,(20-14*d,40+14*d,31),(-d,d))
            assert s.isInside((480,59.9,25.1))
    print('R06 outside rims and square inner rail edges verified')
    # Slide the two rails over the disc ends, then fit the pre-laminated end
    # panels. The complete sweeps include every intermediate position.
    def sweep(part,distance):
        return cq.Solid.extrudeLinear(wire(part.loops[0]),[wire(h) for h in part.loops[1:]],
                                     (0,0,g.THICK+distance))
    for label,key,_,loc in upper:
        if key not in ('MountRail','MountStop','Cheek'):
            continue
        x,y,_=loc.toTuple()[0]
        if key=='MountRail':
            travel=sweep(rail,36).located(loc)
        else:
            travel=sweep(end if key=='MountStop' else cheek,40).located(loc)
            if key=='Cheek' and x<g.LENGTH/2:
                travel=travel.translate((-40,0,0))
        for k,s in placed:
            if k in ('MountCard','MountDisc') or (key!='MountRail' and k=='MountRail'):
                assert travel.distance(s)>.12,(label,k)
    print('R06 rails slide over the discs and both laminated ends fit')
    g.MOTION.check()
    assert 19 < degrees(g.MOTION.end)<20
    # At both extremes the leading card must meet the top inside edge.
    stops=[s for k,s in placed if k=='Cheek']
    for phase,index in ((0,0),(N-1,-1)):
        cards=[shapes[k].located(loc) for _,k,_,loc in g.mechanism(phase) if k=='MountCard']
        assert cards[index].distance(stops[index])<1e-6
        assert cards[index].intersect(stops[index]).Volume()<1.e-5
    inset=g.LENGTH
    for stepno in range(201):
        for i,t in enumerate(g.MOTION.pose((N-1)*stepno/200)):
            pts=[(x+g.frame.start,z+g.AXIS) for x,z in g.MOTION.corners(i,t)]
            card_section=Polygon(pts)
            for x in (g.frame.inset,g.LENGTH-g.CONTACT):
                assert card_section.intersection(Polygon([(x,0),(x+24,0),(x+24,60),(x,60)])).area<1e-6
            inset=min(inset,*(min(x,g.LENGTH-x) for x,z in pts))
    assert inset>10
    print('R06 end angle',degrees(g.MOTION.end),'minimum inset',inset)


if __name__=='__main__':
    import sys
    tasks={'step':validate_step,'fit':validate_fit,'support':validate_support,'cards':validate_cards,'magnetic':validate_magnetic,'glued':validate_glued}
    requested=sys.argv[1:] or list(tasks)
    tasks["registration"]=validate_registration
    for task in requested:
        tasks[task]()
        print(task,'passed')

