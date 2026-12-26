"""Print at actual size on A2 or tile sheets. Use only for indexing, never as CAM."""
from model import *

svg=['<svg xmlns="http://www.w3.org/2000/svg" width="470mm" height="316mm" viewBox="-235 -158 470 316">',
     '<title>Three-Gear Cascade R04 · Starting positions, crank pointing right</title>']
def poly(p,fill,color='#4c3728',stroke=.45):
    points=' '.join(f'{x:.3f},{-y:.3f}' for x,y in p.exterior.coords)
    svg.append(f'<polygon points="{points}" fill="{fill}" stroke="{color}" stroke-width="{stroke}"/>')
def label(x,y,msg,size=5,color='#263c3a'):
    svg.append(f'<text x="{x:.2f}" y="{-y:.2f}" font-family="Arial,sans-serif" text-anchor="middle" font-weight="bold" font-size="{size}" fill="{color}">{msg}</text>')
def dot(x,y,r,fill):
    svg.append(f'<circle cx="{x:.3f}" cy="{-y:.3f}" r="{r}" fill="{fill}" stroke="#213e39" stroke-width=".34"/>')

svg.append('<rect x="-235" y="-158" width="470" height="316" rx="4" fill="#faf8f3"/>')
poly(outer,'#ead3b0')
poly(space,'#fffdf7')
for x,y,_ in seats:dot(x,y,5.7,'white')
for x in (-R,R):
    poly(turn(sun,9,x),'#1e4551')
    dot(x,0,6,'white')
    label(x,18,'20 T',5,'white')
    for a in range(0,360,90):
        v=math.radians(a)
        dot(x+31*math.cos(v),31*math.sin(v),1.2,'#efe5c8')
for i,(t,color) in enumerate(zip(offsets,['#107b77','#f4ac27','#98d5b5'])):
    x,y,_,a=carrier(t)
    poly(turn(planet,a,x,y),color)
    dot(x,y,7.5,'white')
    label(x,y-2.5,str(i+1),7)
    for u,v in pin_centres(t):dot(u,v,1.5,'#fff')
label(-145,141,'THREE-GEAR CASCADE   /   R04     •     START',5.5)
label(160,141,'CRANK POINTS RIGHT   →',5)
label(118,-146,'Print at 100%   /   Check 160 mm between shafts',5.2)
svg.append('<path d="M-218 149 H-118 M-218 146v6 M-118 146v6" stroke="#263c3a" fill="none" stroke-width=".6"/>')
label(-168,-145,'100 mm',5)
svg.append('</svg>')
(d.root/'Setup.svg').write_text('\n'.join(svg),encoding='utf8',newline='\n')
