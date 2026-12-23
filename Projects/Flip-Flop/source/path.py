"""Prescribed centre paths, rocker travel and display geometry, not a time simulation."""
from model import *

def route():
    frames=[]
    def add(x,y,z,a=ANGLE):
        frames.append([float(x),float(y),float(z),float(a)])
    def line(x,y,z,n=30):
        start=np.array(frames[-1][:3])
        for v in np.linspace(start,[x,y,z],n+1)[1:]:add(*v,frames[-1][3])
    def local(x,z,a):
        v=rotate(a)@[x,0,Z+z,1]
        add(*v[:3],a)
    # Down through the ring, along the fixed ramp, then around its lower edge.
    slope=11/88
    add(0,-87,315)
    line(0,-87,154+44*slope+40*math.hypot(1,slope))
    lip=math.atan(slope)
    line(0,-43+B*math.sin(lip),154+B*math.cos(lip))
    for a in np.linspace(lip,1.08,24)[1:]:add(0,-43+B*math.sin(a),154+B*math.cos(a))
    nose=rotate(ANGLE)@[0,0,Z+54,1]
    alpha=math.acos(-nose[0]/46)
    line(0,0,nose[2]+46*math.sin(alpha),12)
    # The first contact is on the convex nose. The ball rolls into a cradle.
    for a in np.linspace(alpha,math.radians(ANGLE),32)[1:]:
        add(nose[0]+46*math.cos(a),0,nose[2]+46*math.sin(a))
    for a in np.linspace(0,math.radians(90-ANGLE),10)[1:]:
        local(48-2*math.cos(a),54-2*math.sin(a),ANGLE)
    for a in np.linspace(ANGLE,0,20)[1:]:
        local(48-2*math.sin(math.radians(a)),54-2*math.cos(math.radians(a)),a)
    for a in np.linspace(0,-ANGLE,28)[1:]:local(48-15*a/ANGLE,52,a)
    # Tangent to the lowered wing and then onto the outward return.
    height=24.2+169*.11+B*math.hypot(1,.11)
    x,_,z,_=frames[-1]
    line(x+(z-height)/math.tan(math.radians(ANGLE)),0,height)
    line(130,0,height,8)
    a0=-math.atan(.11)
    line(130,-169+B*math.sin(a0),24.2+B*math.cos(a0),64)
    for a in np.linspace(a0,-math.acos((52-24.2)/40),20)[1:]:
        add(130,-169+40*math.sin(a),24.2+40*math.cos(a),-ANGLE)
    line(130,-213,52,10)
    return np.array(frames)

if __name__=='__main__':
    frames=route()
    demo=items+[['Stageball','Ball','Vermilion',T(-130,-213,52).tolist()]]
    data={'probes':PROBES,'groups':groups,'meshes':mesh,'colors':PALETTE,'case':demo,'route':frames.round(6).tolist(),
          'pivot':Z,'angle':ANGLE,'views':{'case':[[.72,-1.89,1.10],1368,1000,1.14,'Flip-Flop']}}
    (ROOT/'assembly.json').write_text(json.dumps(data,separators=(',',':')),encoding='utf-8')
    print(len(items),'wood parts and',len(frames),'path samples')
