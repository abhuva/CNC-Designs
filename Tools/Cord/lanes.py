"""One layout in mm. X runs along the lane, with zero at the centre."""
from pathlib import Path
import math,json
from cord_joint import STATIONS, AXIS, CORD, WIDTH

def shifted(matrix,x,y):
    m=[r[:] for r in matrix]
    m[0][3]+=x
    m[1][3]+=y
    return m

def scene(domino,track):
    d=json.loads(domino.read_text())
    t=json.loads(track.read_text())
    rows=[]
    for side in (-240,240):
        for name,k,colour,m in d['base']:
            rows.append([k,colour,shifted(m,-480,side),'domino'])
    for k,c,m,_,role,*rest in t['models']['trio']:
        rows.append(['T_'+k,c,m,role])
    for side in (-120,0,120):
        for name,k,colour,m in d['base']:
            if k=='Tube':
                rows.append([k,colour,shifted(m,-480,side),'tube'])
    keys={r[0] for r in rows}|{r[1] for r in d['unit']}
    meshes={k:(t['meshes'][k[2:]] if k.startswith('T_') else d['meshes'][k]) for k in sorted(keys)}
    # Both products use the same feet, in the same pattern.
    feet=[(m[0][3],m[1][3]+240) for k,_,m,_ in rows if k=='Foot' and m[1][3]<0]
    assert len(feet)==8
    # Cord Tracks has a plain top and only the foot recesses underneath.
    assert not any(z==9 for a,b,z in meshes['T_Top'][0])
    assert all(any(abs(math.hypot(a-x,b-y)-8.2)<.02 for x,y in feet)
               for a,b,z in meshes['T_Bottom'][0] if z==2)
    for x,y in feet:
        floor=[(a,b) for a,b,z in meshes['T_Bottom'][0] if z==2 and abs(a-x)<8.3 and abs(b-y)<8.3]
        assert len(floor)>10 and all(abs(math.hypot(a-x,b-y)-8.2)<.02 for a,b in floor)
    axes=[x-480 for x in d['xs']]
    # Ease the ends, let the centre of each run keep a steady rolling speed.
    u=t['roll']
    def rolling(fraction):
        ramp=.18
        def ease(v):return v*v/(2*ramp*(1-ramp))
        p=(ease(fraction) if fraction<ramp else 1-ease(1-fraction)
           if fraction>1-ramp else (fraction-ramp/2)/(1-ramp))
        x=400*(1-2*p)
        def sample(samples):
            j=max(0,(abs(x)-u['start'])/(400-u['start']))*(len(samples)-1)
            lo,hi=math.floor(j),math.ceil(j)
            return samples[lo]+(samples[hi]-samples[lo])*(j-lo)
        angle=min(abs(x),u['start'])/u['rollingRadius']+sample(u['radians'])
        return [round(x,6),round(sample(u['rise']),6),round(math.copysign(angle,x),7)]
    travel=[rolling(i/2400) for i in range(2401)]
    # A time in ms for one crossing, followed by a rest at the end.
    timing=dict(wave=3650,ball=round(1650*math.sqrt(40**2-30**2)/u['rollingRadius']),
                delay=[0,640,1140,1640,1480],half=4250,still=2140)
    return dict(stations=[x-480 for x in STATIONS],cordHeight=AXIS,diameter=CORD,rows=rows,meshes=meshes,unit=d['unit'],axes=axes,reverse=d['reverse'],
                pivot=d['pivot'],angles=d['angles'],lean=d['lean'],width=d['width'],contact=d['contact'],feet=feet,travel=travel,timing=timing)

def verify(s):
    t=s['timing']
    assert len(s['axes'])==11 and s['pivot']==24
    assert sum(k=='Block' for k,c,m,r in s['rows'])==4
    angles=s['angles']
    assert len(angles)==901
    assert math.isclose(math.degrees(-angles[0][0]),s['lean'])
    assert math.isclose(math.degrees(angles[-1][-1]),s['lean'])
    assert s['travel'][0][:2]==[400,0] and s['travel'][-1][:2]==[-400,0]
    assert abs(s['travel'][1200][1]+43.3649167-48)<.00001
    assert all(a[0]>=b[0] and a[2]>=b[2] for a,b in zip(s['travel'],s['travel'][1:]))
    assert max(t['wave'],t['ball'])<t['half']
    assert [m[1][3] for k,c,m,r in s['rows'] if r=='ball']==[-120,0,120]
    assert sum(k=='Bottom' for k,c,m,r in s['rows'])==2
    assert sum(k=='T_Bottom' for k,c,m,r in s['rows'])==3
    for y in (-240,-120,0,120,240):
        tubes=[m for k,_,m,_ in s['rows'] if k=='Tube' and m[1][3]==y]
        assert [m[0][3] for m in tubes]==s['stations']
        assert all(m[2][3]==AXIS for m in tubes)
    assert not any('Magnet' in k or 'Backer' in k for k in s['meshes'])


def check_width(meshes):
    for layer in ('Bottom','Middle','Top'):
        for prefix in ('','T_','C_','P_'):
            # Tracks use centred assembly coordinates, other lanes use sheet X.
            vertices = meshes[prefix+layer][0]
            across = [WIDTH/2-y if prefix=='T_' else x for x,y,z in vertices]
            outer = 0 if layer=='Top' else -6
            assert abs(min(across)-outer) < .05 and abs(max(across)-WIDTH) < .001, (prefix,layer)


def build(folder):
    import viewer_pages as vp
    import struct,base64
    here=Path(__file__).resolve().parent
    offline=(here/'viewer.json').exists()
    def model(name):
        if folder.name==name:
            return folder/'view.json'
        return here/(name+'.json') if offline else folder.parent/name/'view.json'
    data=scene(model('Cord-Domino'),model('Cord-Tracks'))
    verify(data)
    curved=json.loads(model('Cord-Curved-Tracks').read_bytes())
    data['defaultView']={'Cord-Tracks':'three','Cord-Domino':'domino','Cord-Curved-Tracks':'curve','Cord-Pendulum':'pendulum'}[folder.name]
    data['curve']={k:curved[k] for k in ('deck','low','drop','motions')}
    assert math.isclose(curved['low']+40-curved['deck'], next(m[2][3] for _,_,m,r in data['rows'] if r=='ball'))
    # The central lane can be exchanged without disturbing either cord.
    for name,key,colour,m in curved['base']:
        if key=='Tube':
            assert m[0][3]-480 in data['stations'] and m[2][3]==data['cordHeight']
            continue
        data['meshes']['C_'+key]=curved['meshes'][key]
        data['rows'].append(['C_'+key,colour,shifted(m,-480,0),'curve'])
    pendulum=json.loads(model('Cord-Pendulum').read_bytes())
    data['pendulum']={k:pendulum[k] for k in ('length','pivot','angle','limit')}
    for section,role in [('base','pendulum'),('moving','swing')]:
        for name,key,colour,m in pendulum[section]:
            if key=='Tube':
                assert m[0][3]-480 in data['stations'] and m[2][3]==data['cordHeight']
                continue
            data['meshes']['P_'+key]=pendulum['meshes'][key]
            data['rows'].append(['P_'+key,colour,shifted(m,-480,0),role])
    check_width(data['meshes'])
    def encode(values,fmt):
        pack=struct.Struct(fmt).pack
        return base64.b64encode(b''.join(pack(*row) for row in values)).decode('ascii')
    for k,(v,f) in data['meshes'].items():
        assert len(v)<65536
        data['meshes'][k]=[encode(v,'<3f'),encode(f,'<3H')]
    data['grain']=vp.plywood_texture()
    finish=here/'finish.js' if offline else here.parent/'Originals/finish.js'
    script='\n'.join(vp.read(f) for f in (finish,here/'wrap.js',here/'motion.js'))
    notes=vp.read(folder/'source/notes.html')
    vp.build_pages(folder,vp.read(here/'controls.html'),script,json.dumps(data,separators=(',',':')),
        notes,credit=folder.name in ('Cord-Tracks','Cord-Domino'),reset='Reset',zoom=[.5,9],pitch=[-1.57,1.57],
        layers={'cord':'Cords and sticks','tubes':'Tubes','balls':'Balls','cards':'Cards','pins':'Hinges',
                'frames':'Frames','pivot':'Crossbar','arms':'Y and stem','bob':'Hanging ball',
                'rivets':'Rivets','rails':'Curved rails','stops':'Stops','deck':'Top sheets','blocks':'End blocks','dowels':'Dowels',
                'middle':'Middle sheets','base':'Bottom sheets'})
