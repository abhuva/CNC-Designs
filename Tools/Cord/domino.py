"""Cord Domino. Generate the 11-card assembly and individual cutting drawings."""
import sys,json,math,ezdxf
from pathlib import Path
from itertools import combinations
repo=Path(__file__).resolve().parents[2]
here=repo/'Projects/Cord-Domino'
cuts=here/'DXF'
sys.path[:0]=[str(repo/'Projects/Domino-Board/source'),str(repo/'Tools/DXF')]
import cadquery as cq
import glued as g
import build as f
from profiles import SheetPart,rect,wire,path
from motion import Fan
import deck
ezdxf.options.write_fixed_meta_data_for_testing=True
WIDTH_CARD,THICK,REACH=70,12,150
BORE=5.3
# Assumed section of alfer 27160. Only the envelope and leaf thickness are catalogue sizes.
BARREL_R, BELOW, TOTAL, LEAF=5,5,29.5,1.2
STEP=13.6
LIP=TOTAL-BELOW
BOND=.1
move=f.move
def hinge():
    # Coordinates in the pin-normal section, Z up. Extend across the entire card width.
    contour=[(-5,-3.8,0),(-3.8,-5,0),(0,-5,1),(0,5,0),(-1.35,5,0),
             (-1.35,STEP,0),(-5+LEAF,STEP,0),(-5+LEAF,LIP,0),(-5,LIP,0)]
    circle=[(-BORE/2,0,1),(BORE/2,0,1)]
    return SheetPart('Leaf',WIDTH_CARD,contour,[circle]).solid

def card():
    # XY in stock = width and height, local +Z along card thickness.
    # Both rebates open through both sides and out of the lower end.
    bottom=BARREL_R+BOND
    body=SheetPart('Card',THICK,path([(-35,bottom),(35,bottom),(35,REACH,9),(-35,REACH,9)])).solid
    for top,depth in ((LIP+BOND,1+LEAF+BOND),(STEP+BOND,6-1.35+BOND)):
        body=body.cut(cq.Solid.makeBox(72,top+1,depth+1,(-36,-1,-1)))
    return body.clean()

b=g.base
N=11
PITCH=80
XS=list(range(PITCH,960,PITCH))
AXIS=24
R=2
end=69.1
WIDTH=48
HEIGHT=12
CORNER=8
ROUND=6
# The stop touches the plywood face at its square upper edge.
fan=Fan(N,PITCH,REACH,12,5,XS[0]-end,36+HEIGHT-AXIS)
def block():
    outline=path([(0,-WIDTH/2,CORNER),(end,-WIDTH/2),(end,WIDTH/2),(0,WIDTH/2,CORNER)])
    blank=SheetPart('Block',HEIGHT,outline)
    top=max(blank.solid.Faces(),key=lambda face:face.Center().z)
    edges=[e for e in top.Edges() if e.Center().x<end-1e-5]
    assert len(edges)==5
    stop=blank.solid.fillet(ROUND,edges)
    assert stop.isValid() and len(stop.Solids())==1
    line=next(e for e in stop.Edges() if abs(e.Center().x-end)<1e-6 and abs(e.Center().z-HEIGHT)<1e-6)
    assert abs(line.Length()-(WIDTH-2*ROUND))<1e-6
    print('block outline and roundover lengths',wire(outline).Length(),sum(e.Length() for e in edges))
    import ezdxf
    doc=ezdxf.new('R2010')
    doc.units=ezdxf.units.MM
    doc.layers.add('Outline')
    blank.draw(doc.modelspace(),0,0,0,'Outline')
    dest=cuts/'End-block-12mm.dxf'
    doc.saveas(dest)
    drawing=ezdxf.readfile(dest)
    assert drawing.units==ezdxf.units.MM and drawing.modelspace().query('LWPOLYLINE')[0].closed
    return stop

def stopped_rims(s):
    # Preserve the flat lands by stopping both roundovers near the centre.
    # These are part of the top blank, left uncut under each support.
    for y,width,r,length in [(0,WIDTH/2,6,9),(end-4,24.5,2,4)]:
        pad=cq.Solid.makeBox(2*(width+r),length,r+1,(60-width-r,y,11-r))
        edges=[e for e in pad.Edges() if abs(e.Center().z-12)<1e-6 and abs(e.Length()-length)<1e-6]
        assert len(edges)==2
        pad=pad.fillet(r,edges)
        s=s.fuse(pad,pad.mirror('XZ',(0,480,0))).clean()
    return s
def throat():
    # Keep the end stop in the middle, clear both corners of the card.
    a=[(24,end-6.8,3.2),(31,end-6.8,3.2),(31,end,3.2),
       (89,end,3.2),(89,end-6.8,3.2),(96,end-6.8,3.2)]
    return path(a+[(120-x,960-y,r) for x,y,r in a])
def seats(stock,top):
    pockets=[]
    for x in XS:
        for i in [14.2,82]:
            seat=cq.Solid.extrudeLinear(wire(rect(i,x-2.6,23.8,5.2,1.6)),[],(0,0,3.6))
            pockets.append(seat.translate((0,0,-1 if top else 9.4)))
    return stock.cut(*pockets).clean()

def drawings(stock):
    def pin_seats(part,doc,m):
        if part.name!="Bottom":
            for x in XS:
                for i in [14.2,82]:
                    m.add_lwpolyline(rect(i,x-2.6,23.8,5.2,1.6),format="xyb",close=True,
                                     dxfattribs={"layer":"Seats_2.6mm"})
    deck.drawings(stock,cuts,pin_seats,layers=("Seats_2.6mm",))
    doc=ezdxf.new("R2010",units=4)
    for layer in ("Outside","Rebate_2.3mm","Rebate_4.75mm","Rivet_3.2mm"):
        doc.layers.add(layer)
    m=doc.modelspace()
    m.add_lwpolyline(path([(-35,5.1),(35,5.1),(35,150,9),(-35,150,9)]),
                     format="xyb",close=True,dxfattribs={"layer":"Outside"})
    for y,layer in [(24.6,"Rebate_2.3mm"),(13.7,"Rebate_4.75mm")]:
        m.add_lwpolyline([(-36,4),(36,4),(36,y),(-36,y)],close=True,dxfattribs={"layer":layer})
    for x in [-24,24]:
        m.add_circle((x,9.35),1.6,dxfattribs={"layer":"Rivet_3.2mm"})
    doc.saveas(cuts/"Card.dxf")
    for p in cuts.glob("*.dxf"):
        d=ezdxf.readfile(p)
        assert d.units==4 and not d.audit().errors,p


def body():
    hole=throat()
    stock=[SheetPart('Bottom',12,deck.perimeter(lower=True)),
           SheetPart('Middle',12,deck.perimeter(lower=True),[hole]),
           SheetPart('Top',12,deck.perimeter(),[hole])]
    parts,rows=b.assembly(stock,sliders=False,dowels=False,magnets=False)
    top=g.round_rim(stock[-1])
    inner=[e for e in top.Edges() if abs(e.Center().z-12)<1e-6 and abs(e.Center().x-24)<1e-4]
    assert len(inner)==1
    parts['Top']=seats(stopped_rims(top.fillet(R,inner)),True)
    parts['Middle']=seats(parts['Middle'],False)
    drawings(stock)
    deck.fit_tubes(parts,rows)
    return parts,rows

def unit(parts):
    # Fasteners in the thicker lower web of the section, away from the pin.
    parts['Shaft']=cq.Solid.makeCylinder(2.5,89,(0,44.5,0),(0,-1,0))
    def cyl(start,length,r):
        return cq.Solid.makeCylinder(r,length,(start,0,0),(1,0,0))
    rivet=cyl(-4.9,10.8,1.5).fuse(cyl(-4.9,.9,2.6),cyl(5,.9,2.6))
    parts['Rivet']=rivet.cut(cyl(-5,12,.9)).clean()
    hole=cyl(-7,14,1.6).fuse(cyl(-6,2,2.75),cyl(5,2,2.75))
    rows=[('Card','Card','Teal',move(0,0,0)),('Holder','Holder','Steel',move(0,0,0)),
          ('Shaft','Shaft','Bar',move(0,0,0))]
    tools=[]
    for i,y in enumerate((-24,24)):
        loc=move(0,y,9.35)
        tools.append(hole.located(loc))
        rows.append(('Rivet'+str(i),'Rivet','Steel',loc))
    parts['Card']=card().located(move(-6,0,0)*f.orient).cut(*tools)
    parts['Holder']=hinge().located(move(0,35,0)*f.along).cut(*tools)
    for _,_,_,loc in rows[-2:]:
        fastener=parts['Rivet'].located(loc)
        for k in ('Card','Holder'):
            assert fastener.distance(parts[k])<1e-6
            assert fastener.intersect(parts[k]).Volume()<1e-6
    assert abs(parts['Holder'].distance(parts['Card'])-.1)<1e-5
    return rows

def moving(unit,phase,fan):
    rows=[]
    for i,(x,t) in enumerate(zip(XS,fan.pose(phase))):
        for n,k,c,loc in unit:
            place=move(x,0,AXIS)
            if k!='Shaft':
                place=place*f.tilt(t)
                if i==0:place=place*cq.Location((0,0,0),(0,0,1),180)
            rows.append((n+'_'+str(i+1),k,c,place*loc))
    return rows

def check(parts,base,unit,fan):
    for k,obj in parts.items():
        assert obj.isValid() and len(obj.Solids())==1,k
    fan.check(900)
    for i in range(901):
        pose=fan.pose(i*(N-1)/900)
        for t in pose:
            assert abs(t)<math.pi/2
        # Check both stops against the moving full-thickness envelope.
        for angles in (pose,[-a for a in pose[::-1]]):
            for x,t in zip(XS,angles):
                if t>=0 or x-151>end:
                    assert x-8>end
                else:
                    assert (x-end)*math.cos(t)+(36+HEIGHT-AXIS)*math.sin(t)>=6-1e-6
        # The neighbouring tips land above the rebate, on the full thickness.
        for a,t in zip(pose,pose[1:]):
            at=min((x,z) for x,z in fan.corners(1,t)[2:]) if abs(t)>abs(a) else max(fan.corners(0,a)[2:])
            x,z=at
            contact=(x*math.sin(a)+z*math.cos(a) if abs(t)>abs(a) else
                     (x-PITCH)*math.sin(t)+z*math.cos(t))
            assert contact>24.6,(i,contact)
    print('floor gap',12-math.hypot(5,3.8),'end',end,'angle',math.degrees(fan.end))
    fixed={k:parts[k].located(loc) for n,k,c,loc in base if k in ('Top','Middle','Bottom')}
    for phase in [0,N-1]:
        name='Card_1' if phase==0 else 'Card_'+str(N)
        card=next(parts[k].located(loc) for n,k,c,loc in moving(unit,phase,fan) if n==name)
        print('end gap',card.distance(fixed['Top']))
        assert card.distance(fixed['Top'])>.5 and card.intersect(fixed['Top']).Volume()<1e-6
    rows=base+moving(unit,(N-1)/2,fan)
    shapes=[parts[k].located(loc) for n,k,c,loc in rows]
    bb=[s.BoundingBox() for s in shapes]
    for i,j in combinations(range(len(rows)),2):
        a,bx=bb[i],bb[j]
        if all(min(getattr(a,t+'max'),getattr(bx,t+'max'))>max(getattr(a,t+'min'),getattr(bx,t+'min'))+1e-5 for t in 'xyz'):
            overlap=shapes[i].intersect(shapes[j]).Volume()
            assert overlap<1e-5,(rows[i][0],rows[j][0],overlap)
    # The lid can approach vertically in this pose. Bound the full XY
    # projection by a rectangle inscribed in the narrowest through opening.
    for row,box in zip(rows,bb):
        if row[1] in ('Card','Holder','Rivet'):
            assert box.xmin>end and box.xmax<960-end
            assert box.ymin>-36 and box.ymax<36
    # As the lid descends, only the upper semicircle of each pin
    # enters the slot. The furthest corner of its rectangular projection
    # clears the R1.6 cutter return at the closed end.
    assert math.hypot(44.5-(45.8-1.6),2.5-(2.6-1.6))<1.6
    for x in XS:
        for y in (-40,40):
            for dz in (-1,1):
                solid=fixed['Top' if dz==1 else 'Middle']
                assert not solid.isInside((x,y,AXIS+dz*2.59))
                assert solid.isInside((x,y,AXIS+dz*2.61))
    print('complete mid-wave fit and vertical cap placement checked')
    return rows

def build():
    parts,base=body()
    print('base ready')
    u=unit(parts)
    stop=parts['Block']=block()
    f.parts.update(parts)
    top=next(parts[k].located(loc) for n,k,c,loc in base if k=='Top')
    land=max(top.Faces(),key=lambda face:face.Center().z)
    for side,phase in enumerate((0,N-1)):
        place=move(0,0,36) if side==0 else cq.Location((960,0,36),(0,0,1),180)
        fitted=stop.located(place)
        bottom=min(fitted.Faces(),key=lambda face:face.Center().z)
        assert bottom.cut(land).Area()<1e-4
        bb=fitted.BoundingBox()
        assert abs((960-bb.xmax if side else bb.xmin))<1e-5
        assert abs((960-bb.xmin if side else bb.xmax)-end)<1e-5
        name='Card_1' if side==0 else 'Card_'+str(N)
        card=next(parts[k].located(loc) for n,k,c,loc in moving(u,phase,fan) if n==name)
        print('end',side,'gap',fitted.distance(card),'contact width',WIDTH-2*ROUND)
        assert fitted.distance(card)<1e-5 and fitted.intersect(card).Volume()<1e-6
        base.append(('Block_'+str(side),'Block','Birch',place))
    rows=check(parts,base,u,fan)
    data=dict(meshes={},pivot=AXIS,xs=XS,reverse=[i==0 for i in range(N)],
              lean=math.degrees(fan.end),width=WIDTH,contact=WIDTH-2*ROUND,
              angles=[fan.pose(i*(N-1)/900) for i in range(901)])
    for name,obj in [('base',base),('unit',u)]:f.render_data(data,obj,name)
    (here/'view.json').write_text(json.dumps(data,separators=(',',':')))
    for name,model in [('Cord-Domino',rows),('End-block-12mm',[('Block','Block','Birch',move(0,0,0))]),('Riveted-Card',u)]:
        f.output_step(model,name,here)
        obj=cq.importers.importStep(str(here/(name+'.step'))).val()
        assert obj.isValid() and len(obj.Solids())==len(model)
        assert math.isclose(sum(parts[k].Volume() for n,k,c,loc in model),obj.Volume(),rel_tol=1e-6)
        print(name,'rechecked')

if __name__=='__main__':build()
