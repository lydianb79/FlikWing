#!/usr/bin/env python3
"""FlikWing 483 - CAD build (CadQuery).

Run from the project root:   .venv/bin/python cad/flikwing.py
Outputs:  out/step/*.step        parts in assembly position + FlikWing_assembly.step
          out/stl/<material>/    parts in PRINT orientation (bed face on z = 0)
          out/parts.json         tessellated assembly for the 3D preview + report data

Wing panels and winglets are designed for SPIRAL VASE MODE (method taken over from the AngelWing project):
every internal feature (ribs, spar tube, key slots, wire channel) is connected to the outside by a thin slit,
so each layer is one closed line.
Env:  FW_ONLY=wing   build the wing only and run the vase check (quick loop)
      FW_ONLY=core   build the body, canopy and trays only
"""
import json
import math
import os
import sys
from math import sin, cos, radians, pi

import cadquery as cq
from cadquery import Vector, Edge, Wire, Solid, Face

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geom as G  # noqa: E402
from flikwing_params import *  # noqa: E402,F401,F403

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out")
WHITE, ORANGE, GREY, BLACK = (0.94, 0.95, 0.96), (0.98, 0.45, 0.10), (0.55, 0.58, 0.63), (0.12, 0.13, 0.15)
RED, BLUE = (0.85, 0.2, 0.18), (0.20, 0.45, 0.90)
Y_W = G.Y_ROOT
VASE = "LW-PLA-VASE"


# ---------------------------------------------------------------- helpers
def V(p):
    return p if isinstance(p, Vector) else Vector(*p)


def box(x0, x1, y0, y1, z0, z1):
    return Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, Vector(x0, y0, z0))


def cyl(p0, p1, r):
    d = V(p1) - V(p0)
    return Solid.makeCylinder(r, d.Length, V(p0), d)


def prism(pts, z0=-60.0, z1=80.0):
    return cq.Workplane("XY").polyline(pts).close().extrude(z1 - z0).translate((0, 0, z0)).val()


def plate(pts, thick):
    """thin solid: planar 3D polygon extruded +-thick/2 along its normal."""
    v = [V(p) for p in pts]
    n = (v[1] - v[0]).cross(v[2] - v[1]).normalized()
    w = Wire.makePolygon([p - n * (thick / 2) for p in v], close=True)
    return Solid.extrudeLinear(w, [], n * thick)


def sec_wire(a, sign=1):
    pts = [V(p) for p in G.section_pts(a, sign)]
    return Wire.assembleEdges([Edge.makeSpline(pts), Edge.makeLine(pts[-1], pts[0])])


def loft(stations):
    """stations: list of signed arc lengths"""
    s = Solid.makeLoft([sec_wire(abs(a), 1 if a >= 0 else -1) for a in stations])
    assert s.isValid() and s.Volume() > 0
    # A loft can be "valid" and still break every boolean (stations too close together make OCC fail silently):
    # intersecting it with its own bounding box must give it back unchanged.
    bb = s.BoundingBox()
    v = s.intersect(box(bb.xmin - 1, bb.xmax + 1, bb.ymin - 1, bb.ymax + 1, bb.zmin - 1, bb.zmax + 1)).Volume()
    assert abs(v - s.Volume()) < 1e-3 * s.Volume(), ("loft fails booleans", stations)
    return s


def cut_all(body, cutters):
    for c in cutters:
        body = body.cut(c)
    return body


def fuse_all(shapes):
    s = shapes[0]
    for o in shapes[1:]:
        s = s.fuse(o)
    return s.clean()


def mirror_y(s):
    return s.mirror("XZ")


def side(v, sign):
    return (v[0], sign * v[1], v[2])


# ---------------------------------------------------------------- pod (fuselage)
def pod_loft(inset=0.0, x0=None, x1=None):
    """superellipse loft of the pod, optionally shrunk and limited to x0..x1 (extra stations at the ends)."""
    xs = [s[0] for s in G.POD_ST]
    if x0 is not None:
        xs = [x0] + [x for x in xs if x0 < x < x1] + [x1]
    wires = []
    for x in xs:
        pts = [Vector(x, y, z) for y, z in G.pod_section(x, inset)]
        wires.append(Wire.assembleEdges([Edge.makeSpline(pts + [pts[0]], periodic=False)]))
    s = Solid.makeLoft(wires, True)
    assert s.isValid() and s.Volume() > 0, ("pod loft", inset)
    return s


# ---------------------------------------------------------------- derived layout numbers
def layout():
    L = {}
    L["cam_z"] = 2.0
    sp = SERVO_POCKET
    xs, ys = (sp["x0"], sp["x0"] + SERVO["l"]), (sp["y0"], sp["y0"] + SERVO["w"])
    # 0.8 mm deeper than the servo needs: room for the flush cover on top of it
    L["servo_floor"] = min(G.surf(y, x, 1) for x in xs for y in ys) - SERVO["t"] - SERVO_COVER["deepen"]
    L["servo_skin"] = min(L["servo_floor"] - G.surf(y, x, -1) for x in xs for y in ys)
    L["spar_wall"] = min(min(SPAR["z"] - SPAR["d"] / 2 - G.surf(y, SPAR["x"], -1), G.surf(y, SPAR["x"], 1) - SPAR["z"] - SPAR["d"] / 2)
                         for y in range(0, int(SPAR["half"]) + 1, 10))
    # floor thickness under the bay and the width of the floor at tray level
    L["floor_min"] = min(FLOOR_Z - G.pod_at(x)[2] for x in range(int(BAY_X[0]), int(BAY_X[1]) + 1, 2))
    # battery deck over the flat O4 Lite: skirts stand on the floor, the deck clears the board by O4TRAY gap
    L["deck_z"] = deck_z()
    L["floor_w_bat"] = 2 * min(G.pod_halfwidth(x, FLOOR_Z + 0.5, SKIN) for x in range(int(BTRAY["x0"]), int(BTRAY["x0"] + BTRAY["l"]) + 1, 2))
    L["tunnel_w"] = BAT["w"] + 0.6 + 2 * BTRAY["wall"] - 2 * BTRAY["skirt"]
    # room above the battery: canopy ceiling minus (deck top + tallest pack)
    bz = L["deck_z"] + BTRAY["t"]
    L["bat_bottom"] = bz
    L["bat_room"] = min(min(G.pod_at(x)[1] - SKIN, G.pod_at(x)[1] - SKIN + TENT_C - BAT["w"] / 2)
                        for x in range(int(BTRAY["x0"]), int(BTRAY["x0"] + BTRAY["l"]) + 1, 2)) - bz
    L["fc_room"] = min(G.pod_at(x)[1] - SKIN for x in (FC["x0"], FC["x0"] + FC["l"])) - (FLOOR_Z + 1.2 + 4.0)
    return L


def deck_z():
    """underside of the battery deck: floor + O4 tray + standoffs + air unit + gap."""
    t = O4TRAY
    return FLOOR_Z + t["t"] + t["post"] + O4["h"] + t["gap"]


def channel_wall(p0, p1, r):
    m = 99.0
    for k in range(61):
        t = k / 60
        x, y, z = (p0[i] + (p1[i] - p0[i]) * t for i in range(3))
        if Y_W + 0.5 < y < SERVO_POCKET["y0"]:
            m = min(m, z - r - G.surf(y, x, -1), G.surf(y, x, 1) - z - r)
    return m


L = layout()
# wire channel, servo end: on the pocket axis, so the channel and its slit run into the pointed tip of the pocket
# exactly (off-axis, the slit and the pocket tip cut a loose island out of the layers where they overlap)
SERVO_P0 = (SERVO_POCKET["x0"] + SERVO["l"] / 2, SERVO_POCKET["y0"] + 1.0, L["servo_floor"] + 2.6)
BAY_P1 = (SERVO_P0[0], 22.0, -3.5)          # wire channel, bay end: straight along y, so its slit meets the pocket apex head-on
L["wire_wall"] = channel_wall(SERVO_P0, BAY_P1, 1.8)
for _k in ("servo_skin", "spar_wall", "wire_wall"):
    assert L[_k] > 1.2, (_k, L[_k])
assert L["floor_min"] >= 1.6, ("bay floor too thin", L["floor_min"])
assert L["floor_w_bat"] >= BAT["w"] + 0.6 + 2 * BTRAY["wall"] + 0.6, ("battery deck does not fit the floor", L["floor_w_bat"])
assert L["tunnel_w"] >= O4TRAY["w"] + 0.6 and L["tunnel_w"] >= O4["w"] + 0.8, ("O4 Lite does not fit between the deck skirts", L["tunnel_w"])
assert O4TRAY["x0"] >= BTRAY["x0"] and O4TRAY["x0"] + O4TRAY["l"] <= BTRAY["x0"] + BTRAY["l"] - 30, "O4 tray must sit under the front of the deck"
assert L["bat_room"] >= BAT["h"] + 1.0, ("battery does not fit under the canopy", L["bat_room"])
assert L["fc_room"] >= FC["h"] + 1.0, ("FC stack does not fit under the canopy", L["fc_room"])
assert BTRAY["x0"] + BTRAY["l"] <= FC["x0"] + FC["l"] / 2 - 17 - 0.3, "battery tray overlaps the FC plate"


# ---------------------------------------------------------------- shared features
def channel(sign):
    """flat 8.6 x 3.6 mm servo wire slot from the servo pocket to the bay: a servo plug passes through."""
    a, b = V(side(SERVO_P0, sign)), V(side(BAY_P1, sign))
    d = b - a
    sd = Vector(d.y, -d.x, 0).normalized()
    return cq.Workplane(cq.Plane(origin=a, xDir=sd, normal=d)).rect(8.6, 3.6).extrude(d.Length).val()


def spar_hole():
    h = SPAR["half"] + 0.6
    return cyl((SPAR["x"], -h, SPAR["z"]), (SPAR["x"], h, SPAR["z"]), (SPAR["d"] + FIT) / 2)


def key_slot(c, d, wide, thin, anchor, slit=True, dn=None):
    """Slot for a joint key centred on joint point c.  d = insertion (and print-up) direction.
    The slot grows at 45 deg from where its slit meets it, so in vase mode every new layer is supported.
    anchor 'end': slit joins the -wide end (upright key).  anchor 'mid': slit joins the middle (flat key).
    Returns [slot, slit] (slit = thin plate from the slot out through the -wide / -thin side)."""
    c, d, wide, thin = V(c), V(d).normalized(), V(wide).normalized(), V(thin).normalized()
    half, W, T = KEY["l"] / 2 + 0.4, KEY["w"] + KEY["fit"], KEY["t"] + KEY["fit"]
    if anchor == "end":
        prof = [(-half - W, -W / 2), (-half, W / 2), (half, W / 2), (half, -W / 2)]
        s0, dn, lead = c + wide * (-W / 2), wide * -1, W
    else:
        prof = [(-half - W / 2, 0), (-half, W / 2), (half, W / 2), (half, -W / 2), (-half, -W / 2)]
        s0, dn, lead = c, (V(dn) if dn is not None else thin * -1), W / 2
    out = [plate([c + d * a + wide * b for a, b in prof], T)]
    if slit:
        pa, pb = s0 - d * (half + lead + 2.0), s0 + d * half
        out.append(plate([pa, pb, pb + dn * 25, pa + dn * 25], SLIT))
    return out


def flat_slot(c, d, wide, thin):
    """plain rectangular key slot for normal-mode parts (no vase slit, no 45 deg lead)."""
    c, d, wide, thin = V(c), V(d).normalized(), V(wide).normalized(), V(thin).normalized()
    half, W = KEY["l"] / 2 + 0.4, KEY["w"] + KEY["fit"]
    return [plate([c + d * a + wide * b for a, b in ((-half, -W / 2), (-half, W / 2), (half, W / 2), (half, -W / 2))],
                  KEY["t"] + KEY["fit"])]


def above(z, x0=-50, x1=400, w=120):
    return box(x0, x1, -w, w, z, 120)


def rear_pyramid(apex):
    """solid ahead of a 45 deg pyramid with its apex at x = apex on the bay axis."""
    zc = (FLOOR_Z + Z_CAN) / 2
    pts = [Vector(apex, 0, zc)]
    base = [(-90, -90), (90, -90), (90, 90), (-90, 90)]
    wires = [Wire.makePolygon([Vector(apex - 90, y, zc + z) for y, z in base], close=True),
             Wire.makePolygon([Vector(apex - 0.01, y / 9000, zc + z / 9000) for y, z in base], close=True)]
    del pts
    return Solid.makeLoft(wires, True).fuse(box(-90, apex - 90, -95, 95, -95, 95))


def tent(c=TENT_C):
    """everything above a 45 deg roof that meets the inner canopy roof c mm either side of the centre line."""
    wires = []
    for x in range(int(BAY_X[0]) - 4, int(BAY_X[1]) + 8, 6):
        T = G.pod_at(x)[1] - SKIN + c
        pts = [(-80, T - 80), (0, T), (80, T - 80), (80, 120), (-80, 120)]
        wires.append(Wire.makePolygon([Vector(x, y, z) for y, z in pts], close=True))
    return Solid.makeLoft(wires, True)


# ---------------------------------------------------------------- centre body (nose + body + canopy)
def build_core():
    st = [0, 6, 12, 18, 24, 30, 36, 42, 48, 54, 60, 66, Y_W]
    wing_c = loft([-a for a in reversed(st[1:])] + st)
    pod = pod_loft()
    raw = wing_c.fuse(pod).clean()

    # electronics bay: pod shrunk by the skin, flat floor, thicker band where canopy and body meet
    xb0, xb1 = BAY_X
    in_skin = pod_loft(SKIN, xb0, xb1)
    in_rim = pod_loft(RIM, xb0, xb1)
    zr0, zr1 = Z_CAN - 6.0, Z_CAN + 3.0
    bay = fuse_all([in_skin.intersect(box(xb0, xb1 + 20, -60, 60, FLOOR_Z, zr0)),
                    in_rim.intersect(box(xb0, xb1 + 20, -60, 60, zr0, zr1)),
                    in_skin.intersect(box(xb0, xb1 + 20, -60, 60, zr1, 80))])
    # rear end of the bay: a 45 deg pyramid capped at x = BAY_X[1] + 3, so the rear body piece (printed standing on
    # its front face) needs no long bridge over the bay
    bay = bay.intersect(rear_pyramid(xb1 + 14.0)).intersect(box(-50, xb1 + 3.0, -60, 60, -60, 80))
    # canopy roof: 45 deg tent inside the hollow, so the canopy prints rim-down without support
    bay = bay.cut(tent().intersect(above(Z_CAN + 3.0)))
    # canopy: the pod above the split plane between CANOPY_X, hollow over the bay
    cx0, cx1 = CANOPY_X
    can_zone = pod.intersect(box(cx0, cx1, -60, 60, Z_CAN, 80))
    canopy = can_zone.cut(bay)
    # front tongues: reach forward under the roof of the body ring ahead of the canopy
    tongues = []
    # (at the sides, |y| 16-20 mm, so they pass outside the upright O4 Lite board)
    zA, zB = G.pod_roof(cx0 - 6, 20.0, SKIN), G.pod_roof(cx0 + 3, 20.0, SKIN)
    for sg in (-1, 1):
        y0, y1 = sorted((sg * 16.0, sg * 20.0))
        prof = [(cx0 - 6, zA - 1.8), (cx0 - 6, zA - 0.25), (cx0 + 3, zB + 0.8), (cx0 + 3, zB - 1.8)]
        tg = cq.Workplane("XZ").polyline(prof).close().extrude(-(y1 - y0)).val().translate(Vector(0, y0, 0))
        tongues.append(tg)
    canopy = fuse_all([canopy] + tongues)
    for mx, my in MAGNETS:                               # magnet pockets from below
        canopy = canopy.cut(cyl((mx, my, Z_CAN - 1), (mx, my, Z_CAN + 2.2), 2.58))
    # NACA duct: a submerged ramp in the canopy roof that opens into the bay over the O4 Lite
    n = NACA
    ztop = lambda x: G.pod_at(x)[1]                      # noqa: E731
    ramp = cq.Workplane("XY").polyline([(n["x0"], -n["w0"] / 2), (n["x1"], -n["w1"] / 2), (n["x1"], n["w1"] / 2), (n["x0"], n["w0"] / 2)]) \
        .close().extrude(60).translate((0, 0, -10)).val()
    floor_pts = [(n["x0"], ztop(n["x0"]) + 0.2), (n["x1"], ztop(n["x1"]) - n["depth"]), (n["x1"], 80), (n["x0"], 80)]
    wedge = cq.Workplane("XZ").polyline(floor_pts).close().extrude(30, both=True).val()
    canopy = canopy.cut(ramp.intersect(wedge))
    canopy = canopy.cut(box(n["x1"] - 9.0, n["x1"], -n["w1"] / 2 + 1, n["w1"] / 2 - 1, -10, 80).intersect(above(ztop(n["x1"]) - n["depth"] - 0.01)))
    for yc in EXHAUST_Y:                                 # rear vents over the flight controller, along the flow
        canopy = canopy.cut(box(EXHAUST_X[0], EXHAUST_X[1], yc - 0.9, yc + 0.9, Z_CAN + 4, 80))
    canopy = canopy.clean()

    cz = L["cam_z"]
    cutters = [bay, can_zone]
    # camera pocket, tilted up by CAM tilt, recessed behind the nose face; cable passage into the bay
    cw, ch, cd = CAM["w"] + CAM["fit"], CAM["h"] + CAM["fit"], CAM["d"] + CAM["recess"] + 0.5
    pocket = box(-2, cd, -cw / 2, cw / 2, -ch / 2, ch / 2).rotate(Vector(0, 0, 0), Vector(0, 1, 0), -CAM["tilt"]).translate(Vector(0, 0, cz))
    cutters.append(pocket)
    # cable tunnel to the bay, down to the level of the O4 Lite connector: the cable runs straight back with a gentle drop
    cutters.append(box(cd - 3, xb0 + 2, -4.5, 4.5, FLOOR_Z + 2.0, cz + 2.0))
    for sg in (-1, 1):                                  # cooling intakes beside the camera, straight onto the O4 Lite
        y0, y1 = sorted((sg * INTAKES["y"][0], sg * INTAKES["y"][1]))
        cutters.append(box(-1, xb0 + 2, y0, y1, INTAKES["z"][0], INTAKES["z"][1]))
    mag_layer = box(-50, 400, -60, 60, Z_CAN - 2.2, Z_CAN + 1)
    for mx, my in MAGNETS:
        cutters.append(cyl((mx, my, -60), (mx, my, 80), 2.6).intersect(mag_layer))
    cutters.append(spar_hole())
    yr = Y_W
    for sg in (-1, 1):
        cutters.append(channel(sg))
        for ky, kz in NOSE_KEYS:
            cutters += flat_slot((G.X_NOSE, sg * ky, kz), (1, 0, 0), (0, 0, 1), (0, 1, 0))
        for x in ROOT_KEYS_X:                           # keys of the glued wing root
            cutters += flat_slot((x, sg * yr, G.zmid(yr, x)), (0, sg, 0), (1, 0, 0), (0, 0, 1))
    for ky in MID_KEYS_Y:                               # keys between the front and rear body pieces
        cutters += flat_slot((X_MID, ky, G.zmid(abs(ky), X_MID)), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    zc = G.MOTOR_Z
    cutters.append(box(G.POD_X1 - 13.5, G.POD_X1 + 1, -5.65, 5.65, zc - 5.65, zc + 5.65))   # motor mount socket
    # motor wire tunnel from the bay to the motor socket
    cutters.append(cyl((xb1 - 2, 0, FLOOR_Z + 6.0), (G.POD_X1 - 12, 0, zc - 1.0), 3.0))   # under the spar
    core = cut_all(raw, cutters)
    # CG marks: two rounded nubs under the wing centre section, 60 mm either side, sticking out 2.5 mm. A peg rooted
    # 3 mm inside the skin, so the fuse has real overlap (a bare 2 mm sphere on the skin was silently lost).
    v0 = core.Volume()
    for sg in (-1, 1):
        zs = G.surf(60, G.X_CG, -1)
        peg = cyl((G.X_CG, sg * 60, zs + 3.0), (G.X_CG, sg * 60, zs), 3.5)
        tip = Solid.makeCone(3.5, 1.2, 2.5, Vector(G.X_CG, sg * 60, zs), Vector(0, 0, -1))      # blunt cone, 2.5 mm out
        core = core.fuse(peg.fuse(tip))
    core = core.clean()
    # the part outside the skin alone is 2 x ~45 mm3; a lost tip (spheres were dropped twice) fails this
    assert core.Volume() > v0 + 2 * 35.0, ("CG nubs were not added", core.Volume() - v0)
    nose = core.intersect(box(-5, G.X_NOSE, -80, 80, -80, 80))
    front = core.intersect(box(G.X_NOSE, X_MID, -80, 80, -80, 80))
    rear = core.intersect(box(X_MID, 340, -80, 80, -80, 80))
    return nose, (front, rear), canopy


def build_skid():
    """belly skid: 1 mm PLA shell under the pod centre line, glued on with UHU Por, replaceable."""
    sk = SKID
    pod = pod_loft()
    outline = prism([(sk["x0"], 0), (sk["x0"] + sk["w"], sk["w"]), (sk["x1"] - sk["w"], sk["w"]), (sk["x1"], 0),
                     (sk["x1"] - sk["w"], -sk["w"]), (sk["x0"] + sk["w"], -sk["w"])])
    return pod.translate(Vector(0, 0, -sk["t"])).intersect(outline).cut(pod).clean()


# ---------------------------------------------------------------- trays (PLA)
def build_battery_tray():
    """Battery deck: a flat deck with side walls, a front stop, a strap slot pair and a 5 mm scale on the wall tops,
    standing on two full-length side skirts. The skirts straddle the flat O4 Lite tray (front) and the ESC (rear):
    deck, skirts and floor form a tunnel that the nose intakes blow through, over and under the air unit."""
    b = BTRAY
    x0, x1 = b["x0"], b["x0"] + b["l"]
    wi = BAT["w"] + 0.6
    wo = wi + 2 * b["wall"]
    z0 = deck_z()
    zt = z0 + b["t"]
    tray = box(x0, x1, -wo / 2, wo / 2, z0, zt)
    for sy in (-1, 1):                                               # side walls
        y0, y1 = sorted((sy * wi / 2, sy * wo / 2))
        tray = tray.fuse(box(x0, x1, y0, y1, zt, zt + b["lip"]))
    tray = tray.fuse(box(x0, x0 + 1.6, -wo / 2, wo / 2, zt, zt + b["lip"] + 2))       # front stop
    for sy in (-1, 1):                                               # skirts down to the floor
        y0, y1 = sorted((sy * (wo / 2 - b["skirt"]), sy * wo / 2))
        tray = tray.fuse(box(x0, x1, y0, y1, FLOOR_Z, z0 + 0.01))
        # cable windows in the skirts (O4 Lite power + antenna, ESC leads)
        for xa, xb in ((x0 + 12, x0 + 24), (x1 - 24, x1 - 8)):
            tray = tray.cut(box(xa, xb, y0 - 0.1, y1 + 0.1, FLOOR_Z + 1.5, z0 - 1.0))
    xs = x1 - 27                                                     # one strap slot pair over the ESC (not over the O4)
    for sy in (-1, 1):
        y0, y1 = sorted((sy * (wi / 2 - 0.2), sy * (wi / 2 - 3.2)))
        tray = tray.cut(box(xs, xs + 17, y0, y1, -60, 60))
    # the deck stays closed over the O4 Lite (heat shield for the pack); lightening window over the ESC only
    tray = tray.cut(box(x1 - 24, x1 - 4, -7, 7, z0 - 0.1, zt + 0.1))
    for k in range(0, int(b["l"]) - 4, 5):                           # scale on the wall tops: notches every 5 mm
        deep = 0.9 if k % 10 == 0 else 0.5
        for sy in (-1, 1):
            y0, y1 = sorted((sy * wi / 2, sy * wo / 2))
            tray = tray.cut(box(x0 + 1.6 + k - 0.3, x0 + 1.6 + k + 0.3, y0 - 0.1, y1 + 0.1, zt + b["lip"] - deep, 80))
    return tray.clean()


def build_o4_tray():
    """Flat O4 Lite tray on the bay floor, under the front of the battery deck. Four 1.5 mm standoffs (M2 on
    25.5 mm) so air passes under the board too, an open centre, and a cable notch in the front edge. Turn the air unit
    (90 deg steps) so that its camera connector faces forward: the camera cable then runs straight back from the
    camera with only a gentle drop and no bend at the connector."""
    t = O4TRAY
    x0, x1, w = t["x0"], t["x0"] + t["l"], t["w"]
    z0 = FLOOR_Z
    zt = z0 + t["t"]
    cx = (x0 + x1) / 2
    tr = box(x0, x1, -w / 2, w / 2, z0, zt)
    tr = tr.cut(box(cx - 8.5, cx + 8.5, -8.5, 8.5, -60, 60))                      # open centre
    tr = tr.cut(box(x0 - 1, x0 + 4, -6, 6, -60, 60))                              # camera cable notch
    p = O4["pattern"] / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = (cx + sx * p, sy * p)
            tr = tr.fuse(cyl((c[0], c[1], z0), (c[0], c[1], zt + t["post"]), 2.3))
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = (cx + sx * p, sy * p)
            tr = tr.cut(cyl((c[0], c[1], z0 - 1), (c[0], c[1], zt + t["post"] + 1), 0.85))      # M2 self-tapping
    for sx in (-1, 1):                                                              # two low side rails stiffen the plate
        y0, y1 = sorted((sx * (w / 2 - 1.2), sx * w / 2))
        tr = tr.fuse(box(x0 + 5, x1 - 5, y0, y1, zt, zt + 1.2))
    return tr.clean()


def build_fc_plate():
    """FC plate: flat plate, four posts with diagonal slots for M2 at 20 x 20 to 25.5 x 25.5 mm."""
    cx = FC["x0"] + FC["l"] / 2
    z0 = FLOOR_Z
    p = box(cx - 17, cx + 17, -15.6, 15.6, z0, z0 + 1.2)
    p = p.cut(box(cx - 7, cx + 7, -7, 7, -60, 60))
    mid = sum(FC_PATTERNS) / 4
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = p.fuse(cyl((cx + sx * mid, sy * mid, z0), (cx + sx * mid, sy * mid, z0 + 4.0), 3.4))
    for sx in (-1, 1):
        for sy in (-1, 1):
            pts = [(cx + sx * pat / 2, sy * pat / 2) for pat in FC_PATTERNS]
            n = 6
            for k in range(n + 1):
                u = k / n
                q = (pts[0][0] + (pts[1][0] - pts[0][0]) * u, pts[0][1] + (pts[1][1] - pts[0][1]) * u)
                p = p.cut(cyl((q[0], q[1], z0 - 1), (q[0], q[1], z0 + 6), 0.85))
    return p.clean()


# ---------------------------------------------------------------- wing (right side), vase mode
def hinge_frame():
    a0, a1 = G.ELEVON
    p0 = Vector(G.hinge_x(a0), a0, G.surf(a0, G.hinge_x(a0), 1))
    p1 = Vector(G.hinge_x(a1), a1, G.surf(a1, G.hinge_x(a1), 1))
    h = (p1 - p0).normalized()
    nv = Vector(h.y, -h.x, 0).normalized()          # horizontal, pointing aft
    w = h.cross(nv).normalized()
    if w.z < 0:
        w = w * -1
    return p0, p1, h, nv, w


def halfspace(origin, h, n, length):
    pl = cq.Plane(origin=origin, xDir=h, normal=n)
    return cq.Workplane(pl).center(length / 2, 0).rect(length + 160, 300).extrude(260).val()


def servo_pocket_pts(grow=0.0):
    """hexagon: both ends pointed, so the pocket walls start and finish at 45 deg in the print."""
    sp = SERVO_POCKET
    x0, x1, y0, y1 = sp["x0"] - grow, sp["x0"] + SERVO["l"] + grow, sp["y0"] - grow, sp["y0"] + SERVO["w"] + grow
    hw = (x1 - x0) / 2
    return [(x0, y0), ((x0 + x1) / 2, y0 - hw), (x1, y0), (x1, y1), ((x0 + x1) / 2, y1 + hw), (x0, y1)]


def horn_pocket_pts(grow=0.0):
    """pocket for the horn pin, from the top; its 0.9 mm floor is pierced by hand after printing (a slot right through
    the elevon would cut the vase layers in two)."""
    hx = G.hinge_x(HORN_Y) + HORN["pin_x"]
    a, b = (HORN["pin_w"] + 2 * HORN["fit"]) / 2, (HORN["t"] + 2 * HORN["fit"]) / 2
    x0, x1, y0, y1 = hx - a - grow, hx + a + grow, HORN_Y - b - grow, HORN_Y + b + grow
    # both ends pointed: a flat end that lands on a layer leaves a 0.06 mm sliver the slicer cannot resolve
    return [(x0, y0), ((x0 + x1) / 2, y0 - (x1 - x0) / 2), (x1, y0), (x1, y1), ((x0 + x1) / 2, y1 + (x1 - x0) / 2), (x0, y1)]


def channel_touch_y():
    a, b, poly = SERVO_P0, BAY_P1, servo_pocket_pts()
    ex = 4.3 * math.hypot(b[0] - a[0], b[1] - a[1]) / abs(b[1] - a[1])
    y = Y_W
    while y < a[1]:
        xc = a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])
        xs = [p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1]) for p, q in zip(poly, poly[1:] + poly[:1])
              if (p[1] - y) * (q[1] - y) < 0]
        if xs and xc + ex > min(xs) and xc - ex < max(xs):
            return y
        y += 0.05
    return a[1]


def end_gap(yg, h, under):
    """groove + trailing-edge notch for one elevon end gap starting at spanwise station yg (the gap runs outboard)."""
    gap = ELEVON_GAP
    ang = math.degrees(math.atan2(h.y, h.x))
    zr = 6.0                                           # above the highest skin over the elevon: flat top, then 45 deg
    prof = [(0, -60), (0, 60), (gap, 60), (gap, zr), (gap + zr + 60, -60)]

    def place(solid):
        return solid.rotate(Vector(0, 0, 0), Vector(0, 0, 1), ang).translate(Vector(G.hinge_x(yg), yg, 0))
    groove = place(cq.Workplane("XZ").polyline(prof).close().extrude(80.5).val().translate(Vector(0, 0.5, 0)))
    u_te = G.te(yg) - G.hinge_x(yg)
    notch = place(box(0, gap, -(u_te + 8), -(u_te - 1.5), -60, 60))        # through the thin trailing edge
    return [under.intersect(groove), notch]


def build_wing():
    raw = loft([Y_W] + list(range(80, int(G.F) - 4, 10)) + [G.F])   # no two stations closer than ~5 mm
    # Tools are copies of the wing itself moved down, never a separately lofted surface (AngelWing lesson:
    # two lofts of the "same" shape differ by a few tenths of a millimetre, which is the whole skin).
    def sunk(dz):
        return raw.translate(Vector(0, 0, -dz))
    under = sunk(TOP_SKIN)
    p0, p1, h, nv, w = hinge_frame()
    a0, a1 = G.ELEVON
    span = (p1 - p0).Length
    cut = []

    # 1. ribs
    yr0, yr1 = Y_W - 1, G.F - 10.0          # ribs stop before the tip: the winglet plug goes in there
    ys = [yr0 + (yr1 - yr0) * k / 30 for k in range(31)]
    planform = prism([(G.le(y) + 7, y) for y in ys] + [(G.hinge_x(y) - 9, y) for y in reversed(ys)])
    ca, cb = V(SERVO_P0), V(BAY_P1)
    cn = Vector(cb.y - ca.y, ca.x - cb.x, 0).normalized() * 6.5
    clear = [prism(servo_pocket_pts(2.5)),
             box(SPAR["x"] - 4.6, SPAR["x"] + 4.6, 0, SPAR["half"] + 3, -80, 80),
             prism([(ca.x + cn.x, ca.y + cn.y), (cb.x + cn.x, cb.y + cn.y), (cb.x - cn.x, cb.y - cn.y), (ca.x - cn.x, ca.y - cn.y)])]
    clear += [box(x - 6.5, x + 6.5, Y_SPLIT_ - 14, Y_SPLIT_ + 11, -80, 80) for x in SPLIT_KEYS_X]
    clear += [box(x - 6.5, x + 6.5, 0, Y_W + 11, -80, 80) for x in ROOT_KEYS_X]
    rib_zone = cut_all(under.intersect(planform), clear)
    n_ribs = 0
    for fam in (RIB_A, RIB_B):
        c = fam["c0"]
        while c <= fam["c1"]:
            xa, xb = c + fam["slope"] * (yr0 - 60), c + fam["slope"] * (yr1 - 60)
            s = plate([(xa, yr0, -60), (xb, yr1, -60), (xb, yr1, 80), (xa, yr0, 80)], SLIT).intersect(rib_zone)
            if s.Volume() > 0.5:
                cut.append(s)
                n_ribs += 1
            c += fam["step"]

    # 2. spar tube + keyhole slit
    cut.append(spar_hole())
    cut.append(plate([(SPAR["x"], Y_W - 1, SPAR["z"]), (SPAR["x"], SPAR["half"] + 0.6, SPAR["z"]),
                      (SPAR["x"], SPAR["half"] + 0.6, -40), (SPAR["x"], Y_W - 1, -40)], SLIT))

    # 3. servo pocket (open to the top) + wire channel with its slit up through the top skin
    cut.append(prism(servo_pocket_pts(), L["servo_floor"], 80))
    cut.append(channel(1))
    a, b = V(SERVO_P0), V(BAY_P1)
    cut.append(plate([a, b, b + Vector(0, 0, 30), a + Vector(0, 0, 30)], SLIT).intersect(box(-50, 500, Y_W - 1, channel_touch_y() + 0.3, -80, 80)))

    # 4. hinge: V-groove from below; the top skin stays as the cut line. TPU link slots just under the skin.
    beta = radians(32)
    nt = (nv * cos(beta) + w * sin(beta)).normalized()
    apex = p0 + w * 0.6
    wedge = halfspace(apex, h, nv, span).cut(halfspace(apex, h, nt, span))
    cut.append(under.intersect(box(-50, 500, Y_W - 3, a1 + ELEVON_GAP, -80, 80)).intersect(wedge))   # this order: OCC fails the other way round
    # End gaps, square to the hinge axis (so a deflecting elevon end only slides in its own plane): a groove from below,
    # up to the 0.8 mm top skin, 1.5 mm wide, with a 45 deg wall on its outboard side so it prints in vase mode.
    # After printing the skin over it is cut along both groove edges and the strip falls out: a real 1.5 mm gap.
    for yg in (a0 - ELEVON_GAP, a1):
        cut += end_gap(yg, h, under)
    link_top, link_bot = sunk(TOP_SKIN - 0.05), sunk(TOP_SKIN + HINGE_LINK["t"] + 0.3)
    # every link slot must stay clear of the horn pocket and the split keys: a link slot (under the top skin) next to
    # a pocket open to the top leaves a sliver of skin that the slicer drops (found by the G-code coverage check)
    hp = [p[1] for p in horn_pocket_pts()]
    busy = [(min(hp), max(hp)), (Y_SPLIT_ - 8.4 - 4.15 - 2.0, Y_SPLIT_ + 8.4)]
    for s0 in HINGE_S:
        s1 = s0 + 7 + HINGE_LINK["w"] + 0.6
        ys = [p0.y + s * h.y + u * nv.y for s, u in ((s0, 0), (s0 + 7, 7), (s1, -7), (s0 + 7, -7), (s1, 7))]
        for b0, b1 in busy:
            assert max(ys) < b0 - 1.5 or min(ys) > b1 + 1.5, ("hinge link at s=%g hits" % s0, (min(ys), max(ys)), (b0, b1))
    for s0 in HINGE_S:
        s1 = s0 + 7 + HINGE_LINK["w"] + 0.6
        prof = [(s0, 0), (s0 + 7, 7), (s1 - 14 * nv.y / h.y, 7), (s1, -7), (s0 + 7, -7)]
        cut.append(prism([(p0.x + s * h.x + u * nv.x, p0.y + s * h.y + u * nv.y) for s, u in prof]).intersect(link_top).cut(link_bot))

    # 5. horn pocket in the elevon, from the top, closed at the bottom
    cut.append(prism(horn_pocket_pts()).intersect(sunk(-0.9)))

    # 6. joint keys at the panel split: two flat keys in the wing + one flat key in the elevon (slits to the underside)
    for x in SPLIT_KEYS_X:
        assert G.surf(Y_SPLIT_, x, 1) - G.surf(Y_SPLIT_, x, -1) > KEY["t"] + 6.0, x
        cut += key_slot((x, Y_SPLIT_, G.zmid(Y_SPLIT_, x)), (0, 1, 0), (1, 0, 0), (0, 0, 1), "mid")
    xe = G.hinge_x(Y_SPLIT_) + 12.0
    cut += key_slot((xe, Y_SPLIT_, G.zmid(Y_SPLIT_, xe)), (0, 1, 0), (1, 0, 0), (0, 0, 1), "mid")

    # 7. glued wing root: three flat keys, slits to the underside
    for x in ROOT_KEYS_X:
        assert G.surf(Y_W, x, 1) - G.surf(Y_W, x, -1) > KEY["t"] + 6.0, x
        cut += key_slot((x, Y_W, G.zmid(Y_W, x)), (0, 1, 0), (1, 0, 0), (0, 0, 1), "mid")

    body = cut_all(raw, cut).clean()
    inner = body.intersect(box(-50, 500, 0, Y_SPLIT_, -80, 80))
    outer = body.intersect(box(-50, 500, Y_SPLIT_, 400, -80, 120))
    print("ribs: %d" % n_ribs)
    return inner, outer, build_winglet(), build_servo_cover(raw)


def build_servo_cover(raw):
    """Flush servo cover (PLA): the pocket outline shrunk by the fit, from the top of the servo up to the wing's own
    skin (cut from the same loft, so it is flush), with a rounded slot over the outer end of the servo for the servo
    arm. Flat underside: prints flat without support. Held by a strip of tape or a dot of UHU Por, removable."""
    sc = SERVO_COVER
    zb = L["servo_floor"] + SERVO["t"]
    cover = prism(servo_pocket_pts(-sc["fit"]), zb, 80).intersect(raw)
    sp = SERVO_POCKET
    x0, x1 = sp["x0"] + sc["slot_end"], sp["x0"] + SERVO["l"] - sc["slot_end"]
    y1 = sp["y0"] + SERVO["w"] + sc["slot_out"]
    y0 = y1 - sc["slot_w"]
    r = (y1 - y0) / 2
    slot = box(x0 + r, x1 - r, y0, y1, -60, 80).fuse(cyl((x0 + r, (y0 + y1) / 2, -60), (x0 + r, (y0 + y1) / 2, 80), r)) \
        .fuse(cyl((x1 - r, (y0 + y1) / 2, -60), (x1 - r, (y0 + y1) / 2, 80), r))
    cover = cover.cut(slot).clean()
    # thinnest point of the cover (it is the wing skin minus the flat underside)
    pts = servo_pocket_pts(-sc["fit"])
    tmin = min(G.surf(p[1], p[0], 1) for p in pts) - zb
    assert tmin >= sc["min_t"], ("servo cover too thin", tmin)
    return cover


def winglet_outline():
    """outline (x, z) of the flat winglet as measured on the Flik: root along the whole tip chord, tall, raked top."""
    wl, y0 = WINGLET, G.F
    xle, xte = G.le(y0), G.te(y0)
    zb = min(G.surf(y0, x, -1) for x in (xle + 5 + k * (xte - xle - 10) / 10 for k in range(11))) - 0.5
    hgt = wl["h"]
    return [(xle + 2, zb), (xte + 6, zb), (xte + 12, zb + hgt), (xte - 45, zb + hgt),
            (xle + 46, zb + 0.82 * hgt), (xle + 24, zb + 0.55 * hgt), (xle + 9, zb + 0.25 * hgt)]


def tip_section(off, x0c, x1c, n=24):
    y0 = G.F
    fr = [x0c + (x1c - x0c) * k / n for k in range(n + 1)]
    lower = fr[1:] if x0c == 0.0 else fr          # at the leading edge upper and lower surface share one point
    return [G.local(y0, xc, 1, off) for xc in reversed(fr)] + [G.local(y0, xc, -1, off) for xc in lower]


def build_winglet():
    """Returns (tip cap, printed winglet).
    Tip cap: a hollow plug (the tip section shrunk by 0.7 mm) that slides into the open top of the vase-printed outer
    panel, closes it and carries the glue, on a 0.8 mm flange the size of the tip. The winglet itself is cut from 2 mm
    coroplast (or 3 mm Depron) with out/winglet_template.dxf and glued onto the flange with UHU Por or hot glue, like
    the flat-cut winglets of the original. Printed winglet: the same plug on a 1.2 mm LW-PLA plate - about 10 g heavier for both."""
    wl, y0 = WINGLET, G.F
    xh = (G.hinge_x(y0) - 3.0 - G.le(y0)) / G.chord(y0)      # plug stays ahead of the hinge (the tip strip behind it is bevelled underneath)
    plug = cq.Workplane("XZ").polyline(tip_section(wl["plug_off"], 0.04, xh)).close().extrude(wl["plug"]).val().translate(Vector(0, y0, 0))
    hole = cq.Workplane("XZ").polyline(tip_section(wl["plug_off"] + wl["plug_wall"], 0.07, xh - 0.04)).close().extrude(wl["plug"] + 1) \
        .val().translate(Vector(0, y0 + 0.5, 0))
    plug = plug.cut(hole)
    flange = cq.Workplane("XZ").polyline(tip_section(0.0, 0.0, 1.0, 36)).close().extrude(-wl["flange"]).val().translate(Vector(0, y0, 0))
    cap = plug.fuse(flange).clean()
    plate_ = cq.Workplane("XZ").polyline(winglet_outline()).close().extrude(-wl["t"]).val().translate(Vector(0, y0, 0))
    full = plug.fuse(plate_).clean()
    return cap, full


def export_winglet_template(path):
    """1:1 DXF of the winglet outline, for cutting it from sheet."""
    pts = winglet_outline()
    xs, zs = [p[0] for p in pts], [p[1] for p in pts]
    w = cq.Workplane("XY").polyline([(x - min(xs), z - min(zs)) for x, z in pts]).close()
    cq.exporters.export(w, path)


Y_SPLIT_ = G.Y_SPLIT


# ---------------------------------------------------------------- PLA / TPU hardware
def build_motor_mount():
    """cap: plug into the 11.3 mm socket in the tail; plate: 1404 motor, slots for 9 x 9 to 12 x 12 mm (M2)."""
    x1, zc = G.POD_X1, G.MOTOR_Z
    def disc(x, t):
        w = Wire.makePolygon([Vector(x, y, z) for y, z in G.pod_section(G.POD_X1, 0.0, 72)], close=True)
        return Solid.extrudeLinear(w, [], Vector(t, 0, 0))
    notch = box(x1 - 20, x1 + 20, -3.6, 3.6, zc + 4.5, zc + 30)            # motor wire exit at the top
    cap = disc(x1, 5).fuse(box(x1 - 13, x1, -5.5, 5.5, zc - 5.5, zc + 5.5))
    cap = cap.cut(cyl((x1 - 14, 0, zc - 1.0), (x1 + 6, 0, zc - 1.0), 2.2))  # wire tunnel continues
    plate_ = disc(x1 + 5, 4).cut(cyl((x1 + 4, 0, zc), (x1 + 10, 0, zc), 3.2))
    for sy in (-1, 1):
        cap = cap.cut(cyl((x1 - 1, sy * 9.0, zc), (x1 + 6, sy * 9.0, zc), 0.8))
        plate_ = plate_.cut(cyl((x1 + 4, sy * 9.0, zc), (x1 + 10, sy * 9.0, zc), 1.15))
    for sy in (-1, 1):
        for sz in (-1, 1):
            a, b = (sy * 4.5, zc + sz * 4.5), (sy * 6.0, zc + sz * 6.0)
            m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            slot = fuse_all([cyl((x1 + 4, q[0], q[1]), (x1 + 10, q[0], q[1]), 1.1) for q in (a, b, m)])
            plate_ = plate_.cut(slot)
    cap = cap.cut(box(x1 + 3, x1 + 6, -2.0, 2.0, zc + 3.0, zc + 12))       # wire notch at the top
    return cap.clean(), plate_.cut(notch.intersect(box(x1 + 4, x1 + 10, -2, 2, zc + 4.5, zc + 30))).clean()


def horn_frame():
    """hinge x, elevon top and bottom z at the pin."""
    hx = G.hinge_x(HORN_Y)
    xp = hx + HORN["pin_x"]
    return hx, G.surf(HORN_Y, xp, 1), G.surf(HORN_Y, xp, -1)


def build_horn():
    """Pin horn, in place on the right elevon: one flat profile (prints lying flat, so the layers run along the arm).
    Arm with 4 pushrod holes straight above the hinge line, a base bar that follows the elevon's top surface, and a
    4 x 2 mm pin that goes through the elevon and 1.6 mm past its underside for the backing plate."""
    hr = HORN
    hx, ztop, zbot = horn_frame()
    xb0, xb1 = hr["base"]
    zs = lambda dx: G.surf(HORN_Y, hx + dx, 1)                       # noqa: E731
    top = max(zs(d) for d in (xb0, xb1, hr["pin_x"])) + hr["base_h"]
    r = 3.0
    zh = ztop + hr["holes"][-1]                                       # top hole height
    arc = [(r * cos(radians(t)), zh + r * sin(radians(t))) for t in range(0, 181, 15)]   # right -> over the top -> left
    prof = [(xb0, zs(xb0))] + [(xb0 + (xb1 - xb0) * k / 8, zs(xb0 + (xb1 - xb0) * k / 8)) for k in range(1, 9)] \
        + [(xb1, top)] + arc + [(-r, ztop + hr["holes"][0] - 2.0), (xb0, top)]
    # profile is (x relative to the hinge, absolute z); remove duplicates, keep order
    seen, pts = set(), []
    for p in prof:
        k = (round(p[0], 3), round(p[1], 3))
        if k not in seen:
            seen.add(k)
            pts.append(k)
    horn = cq.Workplane("XZ").polyline(pts).close().extrude(hr["t"] / 2, both=True).val()
    pw = hr["pin_w"] / 2
    pin_end = zbot - hr["plate"][2] - 0.1
    pin = cq.Workplane("XZ").polyline([(hr["pin_x"] - pw, zs(hr["pin_x"]) + 0.5), (hr["pin_x"] + pw, zs(hr["pin_x"]) + 0.5),
                                       (hr["pin_x"] + pw, pin_end + 0.8), (hr["pin_x"] + pw - 0.8, pin_end),
                                       (hr["pin_x"] - pw + 0.8, pin_end), (hr["pin_x"] - pw, pin_end + 0.8)]).close() \
        .extrude(hr["t"] / 2, both=True).val()
    horn = horn.fuse(pin)
    for hz in hr["holes"]:
        horn = horn.cut(cq.Workplane("XZ").center(0, ztop + hz).circle(hr["hole_d"] / 2).extrude(3, both=True).val())
    return horn.translate(Vector(hx, HORN_Y, 0)).clean()


def build_horn_plate():
    """backing plate: clamps the horn pin under the elevon (rounded, with a slot for the pin)."""
    hr = HORN
    hx, ztop, zbot = horn_frame()
    lx, ly, t = hr["plate"]
    xp = hx + hr["pin_x"]
    p = cq.Workplane("XY").rect(lx, ly).extrude(t).edges("|Z").fillet(2.0).val()
    slot = cq.Workplane("XY").rect(hr["pin_w"] + 2 * hr["fit"], hr["t"] + 2 * hr["fit"]).extrude(t + 2).val().translate(Vector(0, 0, -1))
    return p.cut(slot).translate(Vector(xp, HORN_Y, zbot - t))


def build_key():
    k = cq.Workplane("XY").box(KEY["t"], KEY["l"], KEY["w"]).edges("|X").chamfer(1.2).val()
    x = SPLIT_KEYS_X[0]
    return k.translate(Vector(x, Y_SPLIT_, G.zmid(Y_SPLIT_, x)))


def build_hinge_link():
    p0, p1, h, nv, w = hinge_frame()
    s = HINGE_S[0] + 7 + (HINGE_LINK["w"] + 0.6) / 2
    c = p0 + h * s - w * (TOP_SKIN + 0.15 + HINGE_LINK["t"] / 2)
    placed = cq.Workplane(cq.Plane(origin=c, xDir=h, normal=w)).rect(HINGE_LINK["w"], HINGE_LINK["l"]).extrude(HINGE_LINK["t"] / 2, both=True).val()
    return placed, box(0, HINGE_LINK["w"], 0, HINGE_LINK["l"], 0, HINGE_LINK["t"])


# ---------------------------------------------------------------- checks + export
def tight_bb(s):
    """exact bounding box (CadQuery's default box of a B-spline solid can be a few mm too big, which would leave a
    printed part floating above the bed or make the vase check sample above the part)."""
    from OCP.Bnd import Bnd_Box
    from OCP.BRepBndLib import BRepBndLib
    b = Bnd_Box()
    BRepBndLib.AddOptimal_s(s.wrapped, b, False, False)
    return cq.occ_impl.geom.BoundBox(b)


def vase_check(ps, name, step=2.0):
    """slice the print-oriented part and count closed loops per layer: vase mode needs exactly one."""
    bb = tight_bb(ps)
    bad, n, z = [], 0, 0.85
    while z < bb.zmax - 0.3:
        sec = Face.makePlane(900, 900, Vector(0, 0, z), Vector(0, 0, 1)).intersect(ps)
        loops = sum(1 + len(f.innerWires()) for f in sec.Faces())
        n += 1
        if loops != 1:
            bad.append((round(z, 1), loops))
        z += step
    print("vase check %-18s %3d layers sampled, %d not single-loop %s" % (name, n, len(bad), bad[:10]))
    return bad


def export_stl(shape, path, lin=0.015, ang=0.1):
    """binary STL with an ABSOLUTE chord tolerance (CadQuery's relative tolerance is coarser than the skin)."""
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.BRepTools import BRepTools
    from OCP.StlAPI import StlAPI_Writer
    BRepTools.Clean_s(shape.wrapped)
    BRepMesh_IncrementalMesh(shape.wrapped, lin, False, ang, True)
    w = StlAPI_Writer()
    w.ASCIIMode = False
    assert w.Write(shape.wrapped, path)


def to_print(shape, rot=None):
    s = shape
    for axis, deg in rot or []:
        s = s.rotate(Vector(0, 0, 0), Vector(*axis), deg)
    bb = tight_bb(s)
    return s.translate(Vector(-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))


def footprint_fits(s):
    best = None
    for deg in range(0, 91, 5):
        bb = s.rotate(Vector(0, 0, 0), Vector(0, 0, 1), deg).BoundingBox()
        m = max(bb.xlen, bb.ylen)
        if best is None or m < best[0]:
            best = (m, deg)
    return best


def main():
    os.makedirs(os.path.join(OUT, "step"), exist_ok=True)
    print("layout:", {k: round(v, 2) for k, v in L.items()})
    only = os.environ.get("FW_ONLY", "")
    X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    if only == "wing":
        inner, outer, winglet, scover = build_wing()
        for nm, sh, rot in (("inner", inner, [(X, 90)]), ("outer", outer, [(X, 90)])):
            cq.exporters.export(cq.Workplane(obj=sh), os.path.join(OUT, "wing_%s_test.step" % nm))
            vase_check(to_print(sh, rot), nm, step=1.0)
        return
    parts = {}
    nose, body, canopy = build_core()
    parts.update({
        "01_nose": (nose, "PLA", GREY, [(Y, -90)], (-45, 0, 0)),
        "02a_body_front": (body[0], "LW-PLA", WHITE, [(Y, -90)], (0, 0, 0)),
        "02b_body_rear": (body[1], "LW-PLA", WHITE, [(Y, -90)], (30, 0, 0)),
        "05_canopy": (canopy, "LW-PLA", ORANGE, [], (0, 0, 70)),
        "06_battery_tray": (build_battery_tray(), "PLA", BLUE, [], (0, 0, 110)),   # stands on its skirts; the deck bridges 32 mm
        "07_o4_lite_tray": (build_o4_tray(), "PLA", BLUE, [], (0, 0, 60)),
        "08_fc_plate": (build_fc_plate(), "PLA", BLUE, [], (0, 0, 95)),
        "13_belly_skid": (build_skid(), "PLA", RED, [(X, 90), (Z, 90)], (0, 0, -45)),
    })
    if only != "core":
        inner, outer, winglet, scover = build_wing()
        cap, mplate = build_motor_mount()
        horn, key, hplate = build_horn(), build_key(), build_horn_plate()
        link, link_flat = build_hinge_link()
        # The A1 moves its bed along Y, so tall thin parts are turned with their long, stiff direction along Y.
        parts.update({
            "03_wing_inner_R": (inner, VASE, WHITE, [(X, 90), (Z, 90)], (0, 60, 0)),
            "03_wing_inner_L": (mirror_y(inner), VASE, WHITE, [(X, -90), (Z, 90)], (0, -60, 0)),
            "04_wing_outer_R": (outer, VASE, WHITE, [(X, 90), (Z, 90)], (0, 100, 0)),
            "04_wing_outer_L": (mirror_y(outer), VASE, WHITE, [(X, -90), (Z, 90)], (0, -100, 0)),
            "04c_winglet_cap_R": (winglet[0], "LW-PLA", ORANGE, [(X, -90)], (0, 40, 0)),        # flange down, plug up
            "04c_winglet_cap_L": (mirror_y(winglet[0]), "LW-PLA", ORANGE, [(X, 90)], (0, -40, 0)),
            "04d_winglet_printed_R_optional": (winglet[1], "LW-PLA", ORANGE, [(X, -90)], (0, 40, 0)),
            "04d_winglet_printed_L_optional": (mirror_y(winglet[1]), "LW-PLA", ORANGE, [(X, 90)], (0, -40, 0)),
            "09_motor_cap": (cap, "PLA", GREY, [(Y, 90)], (50, 0, 0)),
            "10_motor_plate": (mplate, "PLA", BLACK, [(Y, 90)], (75, 0, 0)),
            "11_horn_R": (horn, "PLA", BLACK, [(X, 90)], (20, 60, 35)),
            "11_horn_L": (mirror_y(horn), "PLA", BLACK, [(X, 90)], (20, -60, 35)),
            "11b_horn_plate_R": (hplate, "PLA", BLACK, [], (20, 60, -25)),
            "11b_horn_plate_L": (mirror_y(hplate), "PLA", BLACK, [], (20, -60, -25)),
            "11c_servo_cover_R": (scover, "PLA", BLACK, [], (0, 0, 30)),           # flat underside on the bed
            "11c_servo_cover_L": (mirror_y(scover), "PLA", BLACK, [], (0, 0, 30)),
            "12_joint_key_x16": (key, "PLA", BLACK, [(Y, 90)], (0, 85, 0)),
            "14_hinge_link_x8": (link, "TPU", BLACK, link_flat, (0, 60, 30)),
        })
    asm = cq.Assembly(name="FlikWing_483")
    report, tess = [], []
    for name, (shape, mat, col, rot, ex) in sorted(parts.items()):
        assert shape.isValid(), name
        fname = "%s_%s" % (name, mat)
        os.makedirs(os.path.join(OUT, "stl", mat), exist_ok=True)
        cq.exporters.export(cq.Workplane(obj=shape), os.path.join(OUT, "step", fname + ".step"))
        ps = to_print(shape, rot) if isinstance(rot, list) else rot
        export_stl(ps, os.path.join(OUT, "stl", mat, fname + ".stl"))
        asm.add(shape, name=name, color=cq.Color(*col))
        bb, c = tight_bb(ps), shape.Center()
        fit = footprint_fits(ps)
        vase_bad = len(vase_check(ps, name)) if mat == VASE and not name.endswith("_L") else None
        report.append(dict(name=name, material=mat, volume_cm3=round(shape.Volume() / 1000, 2), area_cm2=round(shape.Area() / 100, 1),
                           cx=round(c.x, 1), cy=round(c.y, 1), cz=round(c.z, 1), print_h=round(bb.zlen, 1),
                           print_x=round(bb.xlen, 1), print_y=round(bb.ylen, 1), bed_square=round(fit[0], 1), bed_rot=fit[1], vase_bad=vase_bad))
        vs, tris = shape.tessellate(0.12, 0.25)
        tess.append(dict(name=name, material=mat, color=list(col), explode=list(ex),
                         pos=[round(v, 2) for p in vs for v in (p.x, p.y, p.z)], idx=[i for t in tris for i in t]))
        print("%-20s %-11s vol %7.2f cm3  area %7.1f cm2  print %5.1f x %5.1f x %5.1f  bed %5.1f @%d" % (
            name, mat, shape.Volume() / 1000, shape.Area() / 100, bb.xlen, bb.ylen, bb.zlen, fit[0], fit[1]))
    if only != "core":
        asm.save(os.path.join(OUT, "step", "FlikWing_assembly.step"))
        export_winglet_template(os.path.join(OUT, "winglet_template.dxf"))
    geo = dict(span=G.SPAN, area_dm2=round(G.AREA / 1e4, 2), mac=round(G.MAC, 1), x_np=round(G.X_NP, 1), x_cg=round(G.X_CG, 1),
               le_sweep=round(math.degrees(G.LE_SWEEP), 1), root_chord=round(G.chord(0), 1), tip_chord=round(G.chord(G.F), 1),
               length=round(G.LENGTH_WITH_MOTOR), layout={k: round(v, 2) for k, v in L.items()})
    with open(os.path.join(OUT, "parts.json"), "w") as f:
        json.dump(dict(geo=geo, report=report, parts=tess), f, separators=(",", ":"))
    print("geo:", geo)


if __name__ == "__main__":
    main()
