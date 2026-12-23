"""Planar guide, swept key, queue and nominal rolling checks. All dimensions in mm."""
from path import *
from shapely.affinity import rotate as turn
def check():
    rails=sh.union_all([p for k,(p,_,_) in profiles.items() if thickness[k]==18])
    assert all(rails.covers(p) for p in marks.values())
    for s in (-1,1):
        centres2d=[sh.Point(s*x,y) for x,y in centres()]
        dist=np.array([rails.distance(pt) for pt in centres2d])
        print('Guide min',dist.min(),centres2d[dist.argmin()])
        assert dist.min()>7.96
    # RHS YZ through the key centre. Offset the second ball up the queue
    # just enough to avoid the leading ball during the crossing of the seat.
    cheek=profiles['Cheek'][0]
    hammer=profiles['Hammer'][0]
    pad=sh.box(5,42,27,50)
    def q(t):
        return np.array([t,seat(t)])
    for a in np.linspace(0,PRESS,89):
        slotpin=turn(sh.Point(44,22).buffer(2),a,origin=PIVOT)
        assert track.covers(slotpin)
        blade=turn(hammer,a,origin=PIVOT)
        assert blade.bounds[1]>0 and blade.bounds[2]<65
        assert turn(pad,a,origin=PIVOT).disjoint(cheek)
        centre=sh.Point(Y,8)
        y=Y
        if blade.distance(centre)<8:
            lo,hi=Y,79
            for _ in range(25):
                mid=(lo+hi)/2
                if blade.distance(sh.Point(mid,8))<8:lo=mid
                else:hi=mid
            y=hi
        for t in (16,16+16/math.hypot(1,.25)):
            assert np.linalg.norm(q(t)-[0,y])>=16
            assert rails.distance(sh.Point(X-t,seat(t)))>7.96
        assert blade.distance(sh.Point(y,8))>7.999
        if a==PRESS:print('Forward seat centre at end',y,'pad drop',50-(press(a)@[0,16,50,1])[2])
    for t in np.linspace(0,queue(2),161):
        assert rails.distance(sh.Point(X-t,seat(t)))>7.96
        assert math.hypot(max(0,t-4),hammer.distance(sh.Point(seat(t),8)))>=8
    for i in [1,2]:assert np.linalg.norm(q(queue(i))-q(queue(i-1)))>15.999
    print('Queue offsets',queue(1),queue(2),'side relief',16-queue(1))
    rise=(max(centres()[:,1])-Y)*math.sin(math.radians(TILT))
    print('Rise',rise,'ideal no-loss rolling speed',math.sqrt(10/7*9.81*rise/1000))
if __name__=='__main__':check()
