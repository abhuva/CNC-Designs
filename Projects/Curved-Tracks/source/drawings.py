"""Annotated 1:1 review sheets. Keep separate from the cut profiles."""
from build import *
from ezdxf.addons.drawing import matplotlib as plot
def start():
    global d,m
    d=document({'Wood':7,'Ball':2,'Notes':7,'Path':4,'Hardware':3,'Centre':1,'Joint':5})
    m=d.modelspace()
def note(x,y,s,h=5):
    m.add_text(s,dxfattribs={'height':h,'layer':'Notes'}).set_placement((x,y))
def line(a,b,l='Wood'):
    m.add_line(a,b,dxfattribs={'layer':l})
def circle(x,y,r,l='Ball'):
    m.add_circle((x,y),r,dxfattribs={'layer':l})
def rectangle(x,y,w,h,l='Wood'):
    m.add_lwpolyline([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],close=True,dxfattribs={'layer':l})
def save_image(name,png):
    save(d,DX/name)
    plot.qsave(m,str(ROOT/png),dpi=122,size_inches=(15,10))
def assembly():
    start()
    note(-450,265,'CURVED TRACKS    /    R01',16)
    note(-450,240,'SINGLE LANE     /     1:1 mm     /     REVIEW ONLY     /     900 x 118     /     Z0 at table',7)
    note(-450,204,'01    Long side     /     running edge R1260     /     R1 roundover on inside only',7)
    rail.draw(m,-442,.5,layer='Wood')
    rectangle(-450,0,900,12,'Hardware')
    for x in (-426,414):rectangle(x,12,12,144)
    for x in (-TRAVEL,0,TRAVEL):circle(x,height(x),40)
    m.add_lwpolyline([(-TRAVEL,height(TRAVEL),tan(asin(TRAVEL/ORBIT)/2)),(TRAVEL,height(TRAVEL),0)],format='xyb',dxfattribs={'layer':'Path'})
    note(-140,169,'748   /   ball centre span between stops',7)
    note(-140,148,'58.03 drop to centre   /   catch on the upslope',6)
    note(-450,-38,'02    Plan     /     60 between inner faces     /     118 lane pitch',7)
    y=-120
    rectangle(-450,y-58,900,111)
    for offset in (-42,30):rectangle(-442,y+offset,884,12)
    for c in (-426,414):rectangle(c,y-29.8,12,59.6)
    rectangle(-450,y+53,900,6,'Hardware')
    rectangle(-450,y-59,900,1,'Hardware')
    for x in MAGS:rectangle(x-4,y+53,8,5,'Ball')
    circle(-TRAVEL,y,40)
    note(-450,-218,'03    Base core     /     900 x 111 x 12     /     mortises offset 2.5 from core centre',7)
    deck.draw(m,-450,-355,layer='Wood')
    note(-450,-237,'Magnet carrier edge     /     11 nominal from outer rail face',5)
    note(-450,-370,'Steel edge     /     16 nominal from outer rail face',5)
    note(-450,-403,'Rail tabs at X -320, 0, 320    /    end panel centres at X +/-420    /    origin at assembled base centre',6)
    save_image('00_Assembly.dxf','Drawing.png')
def sections():
    start()
    note(0,225,'CURVED TRACKS    /    SECTIONS',8)
    note(0,211,'R01    /    1:1 mm    /    REVIEW ONLY    /    dimensions before finish',4)
    note(0,191,'01    Midpoint',5)
    note(151,191,'02    End stop',5)
    note(287,191,'03    Tab dimensions',5)
    y=28
    rectangle(1,y,111,12)
    rectangle(0,y,1,12,'Hardware');rectangle(112,y,6,12,'Hardware')
    for direction in [-1,1]:
        a=59+direction*30
        pts=[(a,y+12,0),(a,y+53,-direction*tan(pi/8)),(a+direction,y+54,0),
            (a+direction*12,y+54,0),(a+direction*12,y+12,0)]
        m.add_lwpolyline(pts,format='xyb',close=True,dxfattribs={'layer':'Wood'})
        line((59,y+height(0)),(a+direction,y+53),'Path')
    circle(59,y+height(0),40)
    line((29,y+24),(89,y+24),'Path')
    note(53,y+26,'60',4)
    note(0,163,'Ball diameter 80   /   R1 edges',3.3)
    note(0,8,'27.83 clear under ball at centre',3.3)
    stop.draw(m,162,20,layer='Wood')
    note(151,8,'59.6 body   /   83 across tips',3.3)
    for i,txt in enumerate(['Plywood 12   /   bit 3.175','Mortises +0.25 total on both axes',
       'Rail foot   80 x 11.5   (3 per rail)','End foot   34 x 11.5   (1 per stop)',
       'Stop ears   42 high, 11.7 projection','Ear Z50 to Z92 above table',
       'Dry-fit against a 60 spacer','Bond before applying oil']):
        note(287,173-13*i,txt,3.8)
    note(0,-17,'04    Joined bases through a magnet     /     table below',5)
    rectangle(1,-52,111,12);rectangle(112,-52,6,12,'Hardware')
    rectangle(112,-50.1,5.1,8.2,'Path');rectangle(112,-50,5,8,'Ball')
    rectangle(118,-52,1,12,'Hardware');rectangle(119,-52,111,12)
    line((114,-52),(101,-65),'Path')
    note(0,-75,'8 x 5 disc inside 6 carrier',3.7)
    line((118.5,-52),(137,-65),'Path')
    note(140,-75,'1 steel on next lane',3.7)
    for i,txt in enumerate(['Blind pocket diameter 8.2 x 5.1 deep','Machine from the glue face only',
       '0.9 nominal uncut face   /   1 gap to steel','Six positions from the left end',
       '75, 225, 375, 525, 675, 825   /   Z6']):
        note(257,-30-i*12,txt,3.6)
    save_image('00_Sections.dxf','Sections.png')
if __name__=='__main__':
    assembly()
    sections()
