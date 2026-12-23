"""Generate the shared 3D assembly and the left-to-right track centre path."""
from model import *

def route():
    # The last section settles against the low wall before entering the seat.
    return sh.LineString([(-X,Y)]+path(8.65)+[(X-t,seat(t)) for t in np.linspace(27,0,109)])
def centres():
    line=route()
    return np.array([line.interpolate(u).coords[0] for u in np.linspace(0,line.length,601)])
if __name__=='__main__':
    world=[[n,k,c,(tilt@m).round(9).tolist()] for n,k,c,m in items]
    data={'case':world,'groups':groups,'colors':PALETTE,'meshes':mesh,'tilt':tilt.tolist(),
          'travel':PRESS,'pivot':PIVOT,'seat':[[X-t,seat(t)] for t in np.linspace(0,34,137)],
          'queue':[queue(i) for i in range(3)],'path':centres().round(6).tolist(),
          'views':{'case':[[.38,-1.05,1.52],1320,1000,1.12,'Finger-Cascade']}}
    (ROOT/'assembly.json').write_text(json.dumps(data,separators=(',',':')),encoding='utf-8')
    print(len(items),'objects. Route length',round(route().length,1))
