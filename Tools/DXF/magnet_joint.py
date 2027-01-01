"""Shared T-shaped magnet seats for the Magnets family. Dimensions in millimetres."""
import math
from round_tabs import PITCH

BLOCK = (20, 10, 10)  # N45, along edge, pole axis, vertical
BACKER = (50, 3, 10)  # S235 flat bar
WALL = 3
FRONT_GAP, BOND = .2, .2
SHOULDER = WALL+FRONT_GAP+BLOCK[1]+BOND
POCKET_END = SHOULDER+BACKER[1]+.8  # Thickness allowance behind the seated strip.

HARDWARE = (
    ("Magnet", BLOCK, WALL + FRONT_GAP + BLOCK[1]/2),
    ("Backer", BACKER, SHOULDER + BACKER[1]/2),
)


def blocks(depth, width=120, length=960):
    """Centres in assembly coordinates. Local +Y is the north pole on both sides."""
    ends = (-200, 0, 200) if width == 600 else (0,)
    for side in (1, -1):
        for station in range(PITCH//2, length, PITCH):
            yield station, side*(width/2-depth), 0
        for across in ends:
            yield length/2 + side*(length/2-depth), across, 90


def pocket(depth=BLOCK[1]):
    """Rounded orthogonal corners as DXF (along, inward, bulge) vertices."""
    shoulder = WALL+FRONT_GAP+depth+BOND
    back = shoulder+BACKER[1]+.8
    neck, wing = (BLOCK[0]+4)/2, (BACKER[0]+4)/2
    r = 1.65  # A 3.175 mm cutter fits the 3.8 mm strip recess.
    corners = [(-neck,WALL,1.8), (neck,WALL,1.8),
               (neck,shoulder,r), (wing,shoulder,r), (wing,back,r),
               (-wing,back,r), (-wing,shoulder,r), (-neck,shoulder,r)]
    def direction(a, b):
        length = math.dist(a[:2], b[:2])
        return (b[0]-a[0])/length, (b[1]-a[1])/length

    loop = []
    for i, (x, y, radius) in enumerate(corners):
        dx,dy = direction(corners[i-1],corners[i])
        ex,ey = direction(corners[i],corners[(i+1)%len(corners)])
        turn = dx*ey-dy*ex
        loop.extend([(x-radius*dx, y-radius*dy, turn*math.tan(math.pi/8)),
                     (x+radius*ex, y+radius*ey, 0)])
    return loop


def magnet_slots(width=120, length=960, *, side_depth=BLOCK[1]):
    """The drawing origin is at the marked end, looking across from the left."""
    for along, left, angle in blocks(0, width, length):
        loop = pocket() if angle else pocket(side_depth)
        if angle:
            sign = 1 if along == 0 else -1
            yield [(width/2-left+sign*u, along+sign*d, b) for u,d,b in loop]
        else:
            sign = 1 if left > 0 else -1
            yield [(width/2-left+sign*d, along-sign*u, b) for u,d,b in loop]
