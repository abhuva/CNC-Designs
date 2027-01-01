"""Paired R06 setups in mm. All coordinates are as seen from the spindle."""
from dataclasses import dataclass

import dock
import magnetic as base
from profiles import document, rect, save

PIN_R = 3
A_LAYERS = {"Pins_6mm":1, "Check_through_4mm":5, "Pocket_2mm":4}
B_LAYERS = {"Check_1mm":5, "Pocket_1.1mm":2, "Pocket_7mm":3, "Pocket_3.5mm":4,
            f"Pocket_{dock.MORTISE_DEPTH:g}mm":1, "Skim_0.5mm":6, "Inside":4, "Outside":7}


@dataclass(frozen=True)
class Setup:
    name: str
    width: int
    height: int
    horizontal: bool
    checks: tuple  # Face B. Offset so an end-for-end error is visible.

    @property
    def pins(self):
        if self.horizontal:
            return [(10,self.height/2),(self.width-10,self.height/2)]
        return [(self.width/2,10),(self.width/2,self.height-10)]

    def flip(self,x,y):
        return (x,self.height-y) if self.horizontal else (self.width-x,y)

    def path(self,folder,face):
        return folder/f"R06_{self.name}_{face}.dxf"


SHEET = Setup("Sheet",1000,950,True,((10,190),(990,640)))
LANE = Setup("Lane",1000,684,True,((10,190),(990,510)))
TEST = Setup("Test",160,160,False,((32,42),(109,104)))
STRIPS = [Setup(name,160,1000,False,((36,10),(118,990))) for name in ("Top","Bottom")]


def circle(space,centre,radius,layer):
    space.add_circle(centre,radius,dxfattribs={"layer":layer})


def setup_files(job,layout,folder,tab_skims):
    a,b=document(A_LAYERS),document(B_LAYERS)
    front,back=a.modelspace(),b.modelspace()
    for centre in job.pins:
        circle(front,centre,PIN_R,"Pins_6mm")
    for centre in job.checks:
        circle(front,job.flip(*centre),2,"Check_through_4mm")
        circle(back,centre,5,"Check_1mm")
    for part,x,y,angle in layout:
        if part.name in ("Bottom","Middle","Top"):
            # Placement of the nominal body origin, excluding the tabs.
            if job.horizontal:
                assert angle==3
                def place(u,v):
                    return x+v,y+base.WIDTH-u
            else:
                assert angle==0
                def place(u,v):
                    return x-part.x0+u,y+v
            if part.name in ("Bottom","Top"):
                feet=base.FEET if part.name=="Bottom" else [(dock.CENTRE-v,u) for u,v in dock.PADS]
                for point in feet:
                    circle(front,job.flip(*place(*point)),base.PAD_R,"Pocket_2mm")
            def contour(loop,layer):
                points=[(*place(u,v),bulge) for u,v,bulge in loop]
                back.add_lwpolyline(points,format="xyb",close=True,dxfattribs={"layer":layer})
            for key,face,depth,loops in dock.POCKETS:
                if key==part.name and face=="Upper":
                    for loop in loops:
                        contour(loop,f"Pocket_{depth:g}mm")
            if part.name=="Middle":
                # Overshoot the tab in the waste. Stop at the body edge.
                for loop in tab_skims:
                    contour(loop,"Skim_0.5mm")
        part.draw(back,x,y,angle)
    save(a,job.path(folder,"A"))
    save(b,job.path(folder,"B"))


def diagram(folder,job,output):
    """Show the actual full-sheet cuts, with face B outlines ghosted on A."""
    import ezdxf
    svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1140 780" '
         'font-family="Arial,sans-serif" fill="#173f3b">',
         '<title>R06 · Two faces of the same sheet</title>',
         '<desc>Turn the sheet about the dashed horizontal line. The left end stays left. '
         'The two orange pins keep their positions and the blue checks swap height.</desc>',
         '<rect width="1140" height="780" fill="#f7f5ef"/>',
         '<text x="40" y="52" font-size="32" font-weight="bold">A · Feet underneath</text>',
         '<text x="600" y="52" font-size="32" font-weight="bold">B · Pockets and profiles</text>']
    faces=[list(ezdxf.readfile(job.path(folder,f)).modelspace()) for f in "AB"]
    for index,left in enumerate((40,600)):
        svg.append(f'<g transform="translate({left} 565) scale(.5 -.5)" stroke-width="2.5">')
        svg.append(f'<rect width="1000" height="{job.height}" fill="#fffdf8" stroke="#79918e"/>')
        if not index:
            svg.append(f'<g transform="translate(0 {job.height}) scale(1 -1)">')
        for layer in ("Outside","Inside"):
            for e in faces[1]:
                if e.dxf.layer==layer:
                    svg.append(base.svg_contour(e,("#d7e8e1" if index else "#efede6") if layer=="Outside" else "#fffdf8",
                         "#23655b" if index else "#d2cfc5"))
        if not index:
            svg.append('</g>')
        for e in faces[index]:
            layer=e.dxf.layer
            if layer.startswith(("Pocket","Skim")):
                if e.dxftype()=="CIRCLE":
                    x,y,_=e.dxf.center
                    svg.append(f'<circle cx="{x:g}" cy="{y:g}" r="{e.dxf.radius:g}" fill="#00685f" stroke="#00685f"/>')
                else:
                    svg.append(base.svg_contour(e,"#007c71","#00685f"))
            if layer.startswith("Check"):
                x,y,_=e.dxf.center
                svg.append(f'<circle cx="{x:g}" cy="{y:g}" r="11" fill="white" stroke="#34679a" stroke-width="6"/>')
        svg.append(f'<path d="M10 {job.height//2}H990" stroke="#c6561b" stroke-width="5" stroke-dasharray="14 9"/>')
        for x,y in job.pins:
            svg.append(f'<circle cx="{x:g}" cy="{y:g}" r="14" fill="#d65b19" stroke="white"/>')
        svg.append('</g>')
    svg.extend(['<circle cx="51" cy="622" r="9" fill="#d65b19"/>',
                '<text x="74" y="630" font-size="26">6 mm pins</text>',
                '<circle cx="323" cy="622" r="8" fill="white" stroke="#34679a" stroke-width="4"/>',
                '<text x="346" y="630" font-size="26">Check holes</text>',
                '<path d="M615 622h68" stroke="#c6561b" stroke-width="3" stroke-dasharray="9 5"/>',
                f'<text x="697" y="630" font-size="26">Flip about Y = {job.height//2} mm</text>',
                '<path d="M40 663H1100" stroke="#c6cec9"/>',
                '<text x="40" y="708" font-size="25">Keep the left end on the left. The grey outlines on A show where the parts will be.</text>',
                f'<text x="40" y="748" font-size="24">1,000 × {job.height} mm · Pin and check symbols enlarged</text></svg>'])
    (output/"R06_Registration.svg").write_text("\n".join(svg),encoding="utf8",newline="\n")


def drawings(directory,base_dir,combined,layout,tab_skims):
    folder=base_dir/"Registration"
    lane=directory/"Registration"
    for path in (folder,lane,combined/"Registration"):
        path.mkdir(exist_ok=True,parents=True)
    # The thin cover needs just one face on the same narrow fixture.
    job=STRIPS[0]
    doc=document({"Pins_6mm":1,"Inside":4,"Outside":7})
    for centre in job.pins:
        circle(doc.modelspace(),centre,PIN_R,"Pins_6mm")
    dock.cover().draw(doc.modelspace(),(job.width-base.WIDTH)/2,(job.height-base.LENGTH)/2)
    save(doc,folder/"R06_Cover_1mm.dxf")
    setup_files(TEST,[],lane,tab_skims)
    setup_files(TEST,[],folder,tab_skims)
    for job,parts,path,output in ((SHEET,layout,combined/"Registration",combined),
                                  (LANE,solo_layout(layout),lane,directory.parent)):
        setup_files(job,[(p,x+10,y,r) for p,x,y,r in parts],path,tab_skims)
        diagram(path,job,output)
    for job in STRIPS:
        part=next(p for p,*_ in layout if p.name==job.name)
        x=(job.width-base.WIDTH)/2+part.x0
        setup_files(job,[(part,x,(job.height-base.LENGTH)/2,0)],lane if job.name=="Top" else folder,tab_skims)


def solo_layout(layout):
    """Drop the two base strips while keeping the deck and casing together."""
    assert [part.name for part,*_ in layout[:3]] == ["Bottom","Middle","Top"]
    return [(part,x,y-(SHEET.height-LANE.height),angle) for part,x,y,angle in layout[2:]]
