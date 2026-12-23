"""Curved Tracks R01. Coordinates in mm. X runs along the lane, Z is up."""
from math import sqrt,asin,atan,tan,pi,cos,sin
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
DX=ROOT/'DXF'
L=900
PITCH=118
GAP=60
STOCK=12
BIT=3.175
FIT=.25
END=442
STOP=414
R=1260
LOW=54
EASE=1
BALL=40
TRAVEL=STOP-BALL
# The fillet centres are 31 mm out from the midplane on radius R+1.
NORMAL=sqrt((BALL+EASE)**2-(GAP/2+EASE)**2)
ORBIT=R+EASE-NORMAL
PEAK=LOW+R-sqrt(R**2-END**2)
MAGS=[-375,-225,-75,75,225,375]
TABS=[-320,0,320]
def height(x):
    return LOW+R-sqrt(ORBIT**2-x*x)
def rail_z(x):
    return LOW+R-sqrt(R**2-x*x)
def params():
    return dict(radius=R,low=LOW,ball=BALL,gap=GAP,orbit=ORBIT,travel=TRAVEL,pitch=PITCH,magnets=MAGS)
