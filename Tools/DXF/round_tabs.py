"""Long-edge joint shared by the magnetic boards, in mm. Return DXF bulges."""
import math

# Round tabs on the left edge, open sockets on the right, looking from Y=0.
TAB_RADIUS = 6
SHOULDER_R = 2.5
SOCKET_PLAY = .5
FACE_TRIM = .5
PITCH = 240
STATIONS = tuple(range(72, 960, PITCH))


def skim_bounds(y):
    """Overrun the tip in the waste, stopping at the body edge."""
    return -TAB_RADIUS-1, y-10, TAB_RADIUS+1, 20


def edge_joint(station, *, socket, width, play=SOCKET_PLAY):
    """Tangent shoulder, nose and shoulder arcs, in DXF contour order."""
    edge = width if socket else 0
    direction = 1 if socket else -1
    radius = TAB_RADIUS + (play if socket else 0)
    # The arc centres are radius + shoulder apart, with the shoulder
    # centre one shoulder radius away from the straight edge.
    half = math.sqrt((radius+SHOULDER_R)**2-SHOULDER_R**2)
    angle = math.atan2(half,SHOULDER_R)
    depth = radius*math.cos(angle)
    run = direction*radius*math.sin(angle)
    blend = direction*math.tan(angle/4)
    return [(edge,station-direction*half,blend),
            (edge-depth,station-run,-direction*math.tan(angle/2)),
            (edge-depth,station+run,blend),
            (edge,station+direction*half,0)]
