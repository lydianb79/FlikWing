"""FlikWing 483 - master geometry (pure python, no CAD kernel).

Printable replica of the Alight Wing Flik. The planform, the pod and the elevon and winglet layout were measured
from photographs of a real Flik (reference/photos/, scale from the 483 mm span; the measured nose-to-motor
length of 300 mm matches the published 305 mm with prop nut). The airfoil is this project's own reflexed
section, thickened just enough for vase-mode printing.

Coordinates (mm): x aft from the nose tip, y right, z up (z = 0 is the wing chord plane at the root).
'a' = spanwise station (the wing is flat; the winglets are separate flat plates).
"""
from math import sin, cos, exp, sqrt, pi, radians, atan, degrees

SPAN = 483.0                     # tip to tip over the winglet plates
WINGLET_T = 2.8                  # tip-cap flange 0.8 + 2 mm coroplast winglet, outside the wing tip
F = SPAN / 2 - WINGLET_T         # wing tip (y)
ARC = 0.0                        # (no blended winglet any more; kept for older tools)
SMAX = F
A_SPLIT = F

Y_ROOT = 72.0                    # centre body / wing panel joint (glued face), just outboard of the shoulder fairing
Y_SPLIT = 156.0                  # inner / outer panel joint
X_NOSE = 20.0                    # PLA nose / LW-PLA body joint

# ---------------------------------------------------------------- planform (measured)
LE_X0, LE_SLOPE = 43.8, 0.642    # leading edge x = LE_X0 + LE_SLOPE * y   (32.7 deg sweep)
TE_X0, TE_SLOPE = 260.5, 0.180   # trailing edge x = TE_X0 + TE_SLOPE * y  (10.2 deg sweep) ...
TE_INNER = 272.2                 # ... but not ahead of this: the straight inner trailing edge / prop notch
SHOULDER = dict(y=55.0, w=10.0, dx=14.0, dt=0.035)   # root fairing: leading edge pulled forward, section thickened
WASHOUT = radians(2.0)
TE_HALF = 0.45                   # half trailing-edge thickness (mm)
STATIC_MARGIN = 0.08
LE_SWEEP = atan(LE_SLOPE)


def g(a, w):
    return exp(-(a / w) ** 2)


def shoulder(a):
    s = SHOULDER
    return exp(-((abs(a) - s["y"]) / s["w"]) ** 2)


def le(a):
    a = abs(a)
    return LE_X0 + LE_SLOPE * a - SHOULDER["dx"] * shoulder(a)


def te(a):
    return max(TE_INNER, TE_X0 + TE_SLOPE * abs(a))


def chord(a):
    return te(a) - le(a)


def tc(a):
    """thickness ratio: a thin wing like the EPP original (7.2 % at the tip), thicker in the root fairing."""
    a = abs(a)
    return 0.072 + 0.014 * g(a, 90) + SHOULDER["dt"] * shoulder(a)


def twist(a):
    return WASHOUT * min(abs(a), F) / F


def spine(a):
    """((y, z) origin, (ny, nz) section up-vector, cant angle): the wing is flat."""
    return (abs(a), 0.0), (0.0, 1.0), 0.0


def yt(x, t, c):
    return 5 * t * (0.2969 * sqrt(x) - 0.1260 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1036 * x ** 4) + TE_HALF / c * x


def yc(x):
    """reflexed camber line: 1.6 % max camber at 30 %, slight up-reflex behind 78 % (self-stable flying wing section)."""
    return 0.14 * x * (1 - x) * (0.78 - x)


def camber(a):
    return 1.0


def local(a, xc, side, off=0.0):
    """section point (x, z_local) at chord fraction xc; side +1 upper / -1 lower; off moves the surface inward."""
    a = abs(a)
    c, w = chord(a), twist(a)
    z = (camber(a) * yc(xc) + side * yt(xc, tc(a), c)) * c - side * off
    dx = xc * c - 0.25 * c
    return le(a) + 0.25 * c + dx * cos(w) - z * sin(w), z * cos(w) + dx * sin(w)


def world(a, xl, zl, sign=1):
    (py, pz), (ny, nz), _ = spine(abs(a))
    return (xl, sign * (py + zl * ny), pz + zl * nz)


def surf(a, x, side, off=0.0):
    """z of the upper(+1)/lower(-1) skin at spanwise y=a and absolute x; off = inward offset."""
    a = abs(a)
    xc = min(max((x - le(a)) / chord(a), 0.0), 1.0)
    for _ in range(3):                      # correct for twist
        xx, zz = local(a, xc, side, off)
        xc = min(max(xc + (x - xx) / chord(a), 0.0), 1.0)
    return local(a, xc, side, off)[1]


def zmid(a, x):
    return 0.5 * (surf(a, x, 1) + surf(a, x, -1))


def cosfr(n):
    return [(1 - cos(pi * k / n)) / 2 for k in range(n + 1)]


def section_pts(a, sign=1, n=28):
    """closed loop start: upper TE -> LE -> lower TE (3D points)."""
    fr = cosfr(n)
    loop = [(x, 1) for x in reversed(fr)] + [(x, -1) for x in fr[1:]]
    return [world(a, *local(a, xc, s), sign) for xc, s in loop]


# elevons: from 1.5 mm outboard of the body to 9 mm before the tip; hinge line nearly unswept (measured)
ELEVON = (Y_ROOT + 2.5, F - 12.0)   # elevon span; a 1.5 mm gap is formed at both ends (inner: Y_ROOT+1 .. +2.5)
HINGE_X = (238.0, 248.0)         # hinge x at the inner / outer elevon end


def hinge_x(a):
    a0, a1 = ELEVON
    return HINGE_X[0] + (HINGE_X[1] - HINGE_X[0]) * (a - a0) / (a1 - a0)


# ---------------------------------------------------------------- fuselage pod (measured plan widths; heights from
# the front view: about 57 mm tall, 2/3 above the wing). x, half width, top z, bottom z. Oval sections.
POD_ST = [
    (0.0, 9.0, 12.5, -6.5),
    (3.0, 13.0, 15.5, -9.0),
    (6.0, 17.0, 18.0, -11.0),
    (10.0, 23.4, 22.0, -14.0),
    (15.0, 28.7, 25.5, -16.0),
    (20.0, 32.7, 28.0, -17.5),
    (30.0, 38.5, 31.0, -19.5),
    (40.0, 42.4, 33.0, -20.5),
    (50.0, 45.4, 34.0, -21.0),
    (60.0, 48.8, 34.5, -21.5),
    (85.0, 50.0, 34.5, -21.5),
    (120.0, 50.0, 33.0, -21.0),
    (160.0, 47.0, 30.0, -19.5),
    (200.0, 41.0, 25.0, -16.0),
    (235.0, 32.0, 18.0, -11.5),
    (258.0, 23.0, 13.0, -7.0),
    (276.0, 15.0, 11.0, -5.0),
]
POD_N = 2.3
POD_X1 = POD_ST[-1][0]           # motor mount face
MOTOR_Z = 3.0                    # motor axis height


def pod_at(x):
    """(half width, top, bottom) of the pod at x, linear between stations."""
    st = POD_ST
    if x <= st[0][0]:
        return st[0][1:]
    for p, q in zip(st, st[1:]):
        if x <= q[0]:
            t = (x - p[0]) / (q[0] - p[0])
            return tuple(p[i] + (q[i] - p[i]) * t for i in (1, 2, 3))
    return st[-1][1:]


def pod_section(x, inset=0.0, n=48):
    """superellipse section points (y, z) at x, shrunk by inset."""
    w, top, bot = pod_at(x)
    w, top, bot = w - inset, top - inset, bot + inset
    zc, hh = (top + bot) / 2, (top - bot) / 2
    pts = []
    for k in range(n):
        t = 2 * pi * k / n
        c, s = cos(t), sin(t)
        pts.append((w * (abs(c) ** (2 / POD_N)) * (1 if c >= 0 else -1), zc + hh * (abs(s) ** (2 / POD_N)) * (1 if s >= 0 else -1)))
    return pts


def pod_roof(x, y, inset=0.0):
    """z of the (inset) pod roof at x and half width y."""
    w, top, bot = pod_at(x)
    w, top, bot = w - inset, top - inset, bot + inset
    zc, hh = (top + bot) / 2, (top - bot) / 2
    u = min(abs(y) / w, 1.0)
    return zc + hh * (1 - u ** POD_N) ** (1 / POD_N)


def pod_halfwidth(x, z, inset=0.0):
    """half width of the (inset) pod section at height z, 0 outside."""
    w, top, bot = pod_at(x)
    w, top, bot = w - inset, top - inset, bot + inset
    zc, hh = (top + bot) / 2, (top - bot) / 2
    u = abs(z - zc) / hh
    if u >= 1:
        return 0.0
    return w * (1 - u ** POD_N) ** (1 / POD_N)


# ---------------------------------------------------------------- aerodynamics (planform estimate)
def aero():
    """wing area, MAC and neutral point (quarter-chord of the MAC) of the planform; the pod ahead of the
    leading-edge line is counted as wing area but not in the neutral point (it is destabilising, if anything)."""
    n = 2000
    S = c2 = cx = 0.0
    for k in range(n):
        a = (k + 0.5) * F / n
        c = chord(a)
        S += c
        c2 += c * c
        cx += c * (le(a) + 0.25 * c)
    S_wing = 2 * S * F / n
    return S_wing, c2 / S, cx / S


AREA, MAC, X_NP = aero()
X_CG = X_NP - STATIC_MARGIN * MAC
LENGTH_WITH_MOTOR = POD_X1 + 5 + 4 + 16 + 5    # cap flange, mount plate, 1404 motor, prop hub / nut

if __name__ == "__main__":
    print("tip y=%.1f  LE sweep %.1f deg  area %.2f dm2  MAC %.1f  NP %.1f  CG %.1f  length %.0f" % (
        F, degrees(LE_SWEEP), AREA / 1e4, MAC, X_NP, X_CG, LENGTH_WITH_MOTOR))
    for y in (0, 40, 55, Y_ROOT, 100, Y_SPLIT, 200, F):
        print("y=%5.1f le=%6.1f te=%6.1f chord=%6.1f t=%5.1f hinge=%6.1f" % (y, le(y), te(y), chord(y), tc(y) * chord(y), hinge_x(y)))
