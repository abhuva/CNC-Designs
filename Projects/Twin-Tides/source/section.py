"""Illustrated section along +Y at X=84 through the right-hand post, at the datum."""
from html import escape
from model import *
from relief import surface

svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="730" viewBox="0 0 1200 730">',
       '<title>Twin Tides · How the boat moves</title>',
       '<rect width="1200" height="730" rx="14" fill="#faf7ef"/>']
def Xp(y): return 326+5.9*y
def Zp(z): return 624-5.9*z
def text(x,y,s,size=21,bold=500,align="start",color="#193e43"):
    svg.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-family="Arial,sans-serif" font-size="{size}" font-weight="{bold}" fill="{color}">{escape(s)}</text>')
def block(a,b,z,t,color):
    svg.append(f'<rect x="{Xp(a)}" y="{Zp(z+t)}" width="{5.9*(b-a)}" height="{5.9*t}" fill="{color}" stroke="#443e35" stroke-width="1"/>')
def call(y,z,label,top,right=False):
    x=Xp(y)
    end=984 if right else 199
    elbow=920 if right else 234
    svg.append(f'<path d="M{x},{Zp(z)} H{elbow} L{end},{top}" stroke="#25444a" stroke-width="1.7" fill="none"/>')
    svg.append(f'<circle cx="{x}" cy="{Zp(z)}" r="4" fill="white" stroke="#25444a" stroke-width="2"/>')
    text(end+10 if right else end-10,top+7,label,20,600,'start' if right else 'end')
text(42,57,"TWIN TIDES    /    R01",21,700,color='#187572')
text(42,104,"The island stays still. The wheel turns underneath.",36,700)
text(42,687,"Section through the right island and a boat at the starting position. Dimensions in mm.",21)
wood,post,teal,ink,amber,pale,stone = '#d7a773','#8d5433','#138e8b','#1b4754','#ffb634','#f6d69d','#c3d6d5'
lo,hi=-20,96
block(lo,hi,0,9,wood)
block(lo,hi,21,6,pale)
block(lo,hi,10.5,9,amber)
block(90,hi,9,12,wood)
block(lo,65.45,27.5,9,ink)
block(90,hi,27,10,wood)
for a,b in [(lo,65.3),(78.7,hi)]: block(a,b,37,6,'#5b9294')
for a,b in [(lo,69.6),(74.4,hi)]: block(a,b,43,6,teal)
for sign in [-1,1]:
    a,b=sorted([sign*6.2,sign*9])
    block(a,b,10.5,26,stone)
    for z in [9,20]:block(*sorted([sign*9.3,sign*12]),z,1,ink)
block(-6,6,0,49,post)
p=np.linspace(lo,54,300)
z=49+surface('StHelens',np.c_[p*0,p],d.shapes['StHelens'][2].boundary)
pts=' '.join(f'{Xp(a):.2f},{Zp(b):.2f}' for a,b in zip(p,z))
svg.append(f'<polygon points="{Xp(lo)},{Zp(49)} {pts} {Xp(54)},{Zp(49)}" fill="{pale}" stroke="#674a33" stroke-width="1.5"/>')
block(88,hi,49,3,wood)
block(66,78,27.25,10,stone)
block(67,77,37.25,5.5,ink)
block(63.3,80.7,50.25,7,'#eb623b')
block(70.5,73.5,27.25,30,amber)
block(66.5,77.5,57.25,4,pale)
block(70,74,61.25,3,post)
call(0,42,'Fixed post',271)
call(-7.6,31,'Hollow hub',377)
call(-14,15,'Timing gear',543)
call(-14,5,'Back',606)
call(78,54,'Wooden hull',245,True)
call(72,46,'Ø3 brass pin',314,True)
call(75,40,'Runner',380,True)
call(75,32,'Sleeve',459,True)
call(80,24,'Deck',520,True)
text(500,205,'St. Helens',20,600,'middle')
text(549,437,'Slotted wheel',20,600,'middle','#ffffff')
text(474,351,'Water',18,600,'middle','#ffffff')
svg.append('</svg>')
(d.root/'Section.svg').write_text('\n'.join(svg), encoding='utf8',newline='\n')
