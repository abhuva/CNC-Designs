"""Sample arrangements in axial coordinates. Each rotation step is 120 degrees."""
from geometry import *
def tile(q,r,key,rot=0):return [q,r,key,rot%3]
cluster=[tile(0,0,'Straight'),tile(-1,0,'EntryA'),tile(1,0,'EntryB'),
         tile(-1,1,'Rock'),tile(0,1,'Hill'),tile(1,-1,'Sand'),tile(0,-1,'Pebbles')]
loop=[tile(0,0,'Ridges')]+[tile(q,r,'Turn60B' if i%2 else 'Turn60A',1+i//2) for i,(q,r) in enumerate(STEPS)]
climb=[tile(q,0,k) for q,k in enumerate(['EntryA','RiseA','High','RiseB','EntryB'],-2)]
fork=[tile(0,0,'ForkA')]+[tile(*STEPS[i],'EntryB',i//2) for i in [0,2,4]]
hairpin=[tile(0,0,'Turn120A'),tile(1,0,'EntryB'),tile(0,1,'EntryA',2)]
textures=[tile(0,0,'Plain')]+[tile(*p,k) for p,k in zip(STEPS,['Pebbles','Rock','Ridges','Hill','Waves','Sand'])]
presets={'Crossing':cluster,'Circuit':loop,'Climb':climb,'Fork':fork,'Fork reversed':[tile(0,0,'ForkB')]+[tile(*STEPS[i],'EntryA',(i+3)//2) for i in [1,3,5]],'Hairpin':hairpin,'Hairpin reversed':[tile(0,0,'Turn120B'),tile(0,1,'EntryA',2),tile(-1,1,'EntryB',1)],'Textures':textures}
def pose(q,r,i):
    a,b=N[i%6]
    x,y=centre((q,r))
    return np.array([[a,-b,0,x],[b,a,0,y],[0,0,1,0],[0,0,0,1]]).round(8).tolist()
PALETTE={'Birch':0xf0c995,'Honey':0xe1a867,'Walnut':0xa8693f,'Maple':0xffdfa8,
         'Sea':0x16877c,'Deep':0x165866,'Apricot':0xf1a438,'Red':0xd55830,'Ink':0x163c45}
def shade(k):
    if k in EDGES:return 'Honey'
    if k in ('Pebbles','Hill'):return 'Birch'
    if k in ('Rock','Ridges'):return 'Honey'
    return 'Sea' if PORTS[k] else 'Birch'
def scene():
    data={'presets':presets,'colors':PALETTE,
          'views':{'trail':[[.42,-1.7,1.52],1440,1080,1.1,'Hexa']}}
    rows=data['trail']=[]
    for q,r,k,t in cluster:rows.append([k,k,shade(k),pose(q,r,2*t)])
    for cell,i,k in border({(q,r) for q,r,_,_ in cluster}):rows.append([k,k,shade(k),pose(*cell,i)])
    return data
