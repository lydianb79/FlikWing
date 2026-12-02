"""FlikWing 483 - master geometry (pure python, no CAD kernel).

An original printable flying wing built to the published numbers of the Alight Wing Flik:
483 mm span, 305 mm length with motor, 9.0 dm2 wing area, carbon spar through a central pod.
No official geometry was used; chords, sweep, airfoil and pod shape are this project's own.

Coordinates (mm): x aft from the nose face, y right, z up.
'a' = arc length along the wing spine from the centreline (the winglet is a bend of the same spine).
"""
from math import sin, cos, exp, sqrt, pi, radians, tan, atan, degrees

# ---------------------------------------------------------------- published targets
SPAN = 483.0
AREA_TARGET = 90000.0            # 9.0 dm2, projected, both sides, including the centre section

# ---------------------------------------------------------------- winglet: a tight upward bend of the wing spine
WL_R, WL_CANT, WL_L = 16.0, radians(84.0), 40.0           # blend radius, cant, straight length
F = SPAN / 2 - WL_R * sin(WL_CANT) - WL_L * cos(WL_CANT)    # end of the flat wing
ARC = WL_R * WL_CANT
SMAX = F + ARC + WL_L
A_SPLIT = F + ARC / 2           # panel / winglet joint at mid-bend: both parts lean 42 deg at most in print (vase mode limit ~45)

Y_ROOT = 46.0                    # centre body / wing panel joint (glued face)
Y_SPLIT = 140.0                  # inner / outer panel joint
X_NOSE = 22.0                    # PLA nose / LW-PLA centre body joint

# ---------------------------------------------------------------- planform
X_LE0 = 69.0                     # leading edge on the centreline
X_TE0 = 293.0                    # trailing edge on the centreline (the centre body is notched for the prop)
TE_SWEEP = radians(9.0)               # trailing-edge sweep: tips end ~23 mm behind the motor (305 mm = fuselage length)
NOTCH_X = 272.0                  # centre body (|y| < Y_ROOT) ends here: the prop turns in the notch
WASHOUT = radians(2.0)
TE_HALF = 0.45                   # half trailing-edge thickness (mm)
HINGE = 0.76                     # elevon hinge line, fraction of chord
STATIC_MARGIN = 0.08


def _le_sweep():
    """leading-edge sweep that gives exactly AREA_TARGET for the flat wing (the bend adds a little, aero() reports it)."""
    cr = X_TE0 - X_LE0
    # A = 2 * F * (cr + ct)/2 with ct = cr - F (tan_le - tan_te), plus the bend counted by aero(); solve the flat part
    s = SPAN / 2
    return atan(tan(TE_SWEEP) + (2 * cr - AREA_TARGET / s) / s)


LE_SWEEP = _le_sweep()


def g(a, w):
    return exp(-(a / w) ** 2)


def le(a):
    a = abs(a)
    if a <= F:
        return X_LE0 + tan(LE_SWEEP) * a
    return le(F) + (tan(LE_SWEEP) + 0.55) * (a - F)


def te(a):
    a = abs(a)
    if a <= F:
        return X_TE0 + tan(TE_SWEEP) * a
    return te(F) + (tan(TE_SWEEP) + 0.12) * (a - F)


def chord(a):
    return te(a) - le(a)


def tc(a):
    """thickness ratio: 11 % on the centreline, 8.5 % at the tip, thinner winglet."""
    a = abs(a)
    if a <= F:
        return 0.085 + 0.025 * g(a, 70)
    return 0.085 - 0.020 * (a - F) / (SMAX - F)


def twist(a):
    return WASHOUT * min(abs(a), F) / F


def spine(a):
    """((y, z) origin, (ny, nz) section up-vector, cant angle) at arc length a >= 0."""
    if a <= F:
        return (a, 0.0), (0.0, 1.0), 0.0
    ph = min((a - F) / WL_R, WL_CANT)
    y, z = F + WL_R * sin(ph), WL_R * (1 - cos(ph))
    d = max(a - F - ARC, 0.0)
    return (y + d * cos(ph), z + d * sin(ph)), (-sin(ph), cos(ph)), ph


def yt(x, t, c):
    return 5 * t * (0.2969 * sqrt(x) - 0.1260 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1036 * x ** 4) + TE_HALF / c * x


def yc(x):
    """reflexed camber line: 1.6 % max camber at 30 %, slight up-reflex behind 78 % (self-stable flying wing section)."""
    return 0.14 * x * (1 - x) * (0.78 - x)


def camber(a):
    """camber factor: full on the flat wing, fading to a symmetric section through the winglet bend.
    (A reflexed section on the tilted winglet makes the slanted vase-mode layers cut it into two islands.)"""
    a = abs(a)
    if a <= F:
        return 1.0
    return max(0.0, 1.0 - (a - F) / ARC)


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
    """z of the upper(+1)/lower(-1) skin at spanwise y=a (flat wing) and absolute x; off = inward offset."""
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


ELEVON = (Y_ROOT + 1.5, F - 4.0)   # 1.5 mm clear of the body side, to just before the winglet bend


def hinge_x(a):
    a0, a1 = ELEVON
    x0, x1 = le(a0) + HINGE * chord(a0), le(a1) + HINGE * chord(a1)
    return x0 + (x1 - x0) * (a - a0) / (a1 - a0)


# ---------------------------------------------------------------- fuselage pod (sits on the centre section)
# x, half width, top z, bottom z  (outer skin). Sections are superellipses (n = 4): flat sides, flat floor.
POD_ST = [
    (0.0, 12.0, 12.5, -11.5),
    (6.0, 16.0, 16.0, -12.5),
    (16.0, 21.0, 20.0, -12.5),
    (30.0, 26.5, 26.5, -13.0),
    (50.0, 30.0, 30.0, -13.0),
    (90.0, 31.0, 31.0, -13.0),
    (130.0, 31.0, 30.0, -12.5),
    (170.0, 28.5, 25.5, -12.5),
    (210.0, 23.5, 21.0, -11.0),
    (240.0, 17.5, 17.0, -8.0),
    (268.0, 12.5, 13.5, -4.5),
]
POD_N = 4.0
POD_X1 = POD_ST[-1][0]           # motor mount face
MOTOR_Z = 4.5                    # motor axis height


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
    n = 2000
    S = c2 = cx = 0.0
    for k in range(n):
        a = (k + 0.5) * SMAX / n
        ph = spine(a)[2]
        if ph > radians(45):
            continue
        c, dy = chord(a), cos(ph)
        if a < Y_ROOT:                      # prop notch in the centre body
            c = min(te(a), NOTCH_X) - le(a)
        S += c * dy
        c2 += c * c * dy
        cx += c * (le(a) + 0.25 * c) * dy
    return 2 * S * SMAX / n, c2 / S, cx / S


# solve the leading-edge sweep so that the projected area matches the published 9.0 dm2 exactly
_lo, _hi = radians(5.0), radians(35.0)
for _ in range(40):
    LE_SWEEP = (_lo + _hi) / 2
    if aero()[0] > AREA_TARGET:
        _lo = LE_SWEEP
    else:
        _hi = LE_SWEEP
AREA, MAC, X_NP = aero()
X_CG = X_NP - STATIC_MARGIN * MAC
LENGTH_WITH_MOTOR = POD_X1 + 4 + 5 + 16 + 12   # cap flange, mount plate, 1404 motor, prop hub / nut

if __name__ == "__main__":
    print("F=%.2f ARC=%.2f SMAX=%.2f split=%.2f LE sweep=%.1f deg" % (F, ARC, SMAX, A_SPLIT, degrees(LE_SWEEP)))
    print("span=%.1f area=%.2f dm2 MAC=%.1f NP=%.1f CG=%.1f length=%.0f" % (SPAN, AREA / 1e4, MAC, X_NP, X_CG, LENGTH_WITH_MOTOR))
    print("root chord %.1f tip chord %.1f  centre thickness %.1f" % (chord(0), chord(F), surf(0, 100, 1) - surf(0, 100, -1)))
    for y in (0, 46, 100, 140, 200, F):
        print("y=%5.1f le=%6.1f te=%6.1f chord=%6.1f t=%5.1f hinge=%6.1f" % (y, le(y), te(y), chord(y), tc(y) * chord(y), hinge_x(y)))
