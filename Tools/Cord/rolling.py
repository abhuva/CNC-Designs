"""Symmetric running profile. Model the ball centre first, then offset for the cutter drawing."""
import math
from math import asin, cos, sin
import numpy as np

STOP = 414
PARK = STOP - 32
EDGE = STOP - 56
POCKET = 35
DEPTH = 8
START = EDGE - 6


def bowl(radius=960, crest=40):
    """Single circular run with a tangent roll onto each level resting spot."""
    # The common normal joins centres separated by radius + crest.
    return [(radius, asin(EDGE/(radius+crest))), (-crest, 0.)]


class Profile:
    def __init__(self, arcs):
        # Each entry starts a signed arc. The last starts the horizontal shelf.
        self.breaks = []
        x = z = s = a = 0.
        for r, b in arcs:
            self.breaks.append((x, z, s, a, r))
            x += r*(sin(b) - sin(a))
            z += r*(cos(a) - cos(b))
            s += r*(b - a)
            a = b
        self.breaks.append((x, z, s, a, 0))

    def point(self, x):
        """Return rise, signed arc length and inclination at longitudinal station x."""
        key = abs(x)
        x0, z0, s0, a, r = next(row for row in reversed(self.breaks) if key >= row[0]-1e-8)
        b = asin(sin(a) + (key-x0)/r) if r else a
        z = z0 + r*(cos(a) - cos(b))
        s = s0 + (r*(b-a) if r else key-x0)
        return z, math.copysign(s, x), math.copysign(b, x)

    def leg(self, start, loss, inertia):
        # Work lost = weight * loss * arc length. Solve for the opposite turn.
        z0, s0, _ = self.point(start)

        def head(x):
            z, s, _ = self.point(x)
            return z0 - z - loss*abs(s-s0)

        assert head(0) > 0
        lo, hi = 0., abs(start)
        sign = -math.copysign(1, start)
        for _ in range(52):
            x = (lo+hi)/2
            if head(sign*x) > 0:
                lo = x
            else:
                hi = x
        end = sign*(lo+hi)/2
        # Cosine spacing resolves both zero-speed ends of the time integral.
        xs = start + (end-start)*(.5 - .5*np.cos(np.linspace(0, math.pi, 901)))
        z, s, _ = np.array([self.point(x) for x in xs]).T
        v = np.sqrt(2*9810*np.maximum(0, z0-z-loss*np.abs(s-s0))/inertia)
        v[0] = v[-1] = 0
        assert np.all(v[1:-1] > 0)
        dt = 2*np.abs(np.diff(s))/(v[1:]+v[:-1])
        return np.r_[0, np.cumsum(dt)], xs

    def motion(self, ball, roll, loss, sink):
        # Hollow sphere, rolling without slip about the line through both contacts.
        inertia = 1 + (2/3)*(ball/roll)**2
        out, first = self.leg(-START, loss, inertia)
        back, second = self.leg(first[-1], loss, inertia)
        assert -START < second[-1] < 0 < first[-1] < START
        # Sample at 10 ms for playback. The two hand movements are separate
        # from the integration, with a pause at the catch before replacing.
        def place(a, b, count):
            return a + (b-a)*(.5 - .5*np.cos(np.linspace(0, math.pi, count+1)))

        def uniform(t, x):
            return np.interp(np.linspace(0, t[-1], round(t[-1]*100)+1), t, x)[1:]

        # Raise the ball clear of the three scallops before moving inwards.
        lift = place(sink, 0, 20)
        xs = np.r_[np.full(len(lift)-1, -PARK), place(-PARK, -START, 35),
                   uniform(out, first), uniform(back, second)]
        catch = (len(xs)-1)*10
        xs = np.r_[xs, np.full(40, second[-1]), place(second[-1], -PARK, 55)[1:],
                   np.full(len(lift)-1, -PARK)]
        travel = [[round(float(x), 5), round(z, 5), round(s/roll, 6)]
                  for x in xs for z, s, _ in [self.point(x)]]
        for i,depth in enumerate(lift):
            for index in (i, -1-i):
                travel[index][1] = round(float(self.point(PARK)[0]-depth), 5)
        return dict(loss=loss, release=550, turn=550+round(out[-1]*100)*10,
                    catch=catch, reset=catch+400, duration=(len(xs)-1)*10,
                    middle=550+1000*np.interp(0, first, out), travel=travel,
                    short=round(float(START+second[-1]), 1))
