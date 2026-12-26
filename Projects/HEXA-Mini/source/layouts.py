"""Sample arrangements in axial coordinates. Each rotation step is 120 degrees."""
from geometry import *
def tile(q,r,key,rot=0):return [q,r,key,rot%3]
cells=[(i,j) for i in range(-2,3) for j in range(-2,3) if max(abs(i),abs(j),abs(i+j))<=2]
patterns={'Rosettes':[tile(i,j,'Loop') for i,j in cells],
          'Weave':[tile(i,j,'Ribbon',i-j) for i,j in cells],
          'Mosaic':[tile(i,j,MOTIFS[(i-2*j)%5],i+j) for i,j in cells],
          'Facets':[tile(i,j,'Prism') for i,j in cells]}
def pose(q,r,i):
    a,b=N[i%6]
    x,y=centre((q,r))
    return np.array([[a,-b,0,x],[b,a,0,y],[0,0,1,0],[0,0,0,1]]).round(8).tolist()
PALETTE={'Birch':0xf0c995,'Honey':0xe1a867,'Walnut':0xa8693f,'Maple':0xffdfa8,
         'Sea':0x16877c,'Deep':0x165866,'Apricot':0xf1a438,'Red':0xd55830,'Ink':0x163c45}
def scene():
    data={'presets':patterns,'colors':PALETTE,
          'views':{'small':[[.5,-1.1,2.4],1440,1080,1.1,'Patterns']}}
    small=data['small']=[]
    for q,r,k,t in patterns['Weave']:
        m=np.array(pose(q,r,2*t))
        m[:2,3]*=S
        color=['Sea','Apricot','Deep'][(q-r)%3]
        small.append([k,k,color,m.tolist()])
    return data
