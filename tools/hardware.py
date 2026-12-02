#!/usr/bin/env python3
"""Simple meshes of the non-printed parts (electronics, spar, motor) in flying position -> out/hardware.json.
Used by tools/render.py and tools/build_viewer.py.   Run after cad/flikwing.py."""
import json
import os
import sys
from math import sin, cos, pi, sqrt, radians

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "cad"))
import geom as G  # noqa: E402
import flikwing_params as P  # noqa: E402
import massprops as MP  # noqa: E402


class M:
    def __init__(self, name, color, explode=(0, 0, 0)):
        self.d = dict(name=name, material="hardware", color=list(color), explode=list(explode), pos=[], idx=[])

    def v(self, p):
        self.d["pos"].extend(round(c, 2) for c in p)
        return len(self.d["pos"]) // 3 - 1

    def box(self, x0, x1, y0, y1, z0, z1, rot_y=0.0, pivot=(0, 0, 0)):
        c = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        if rot_y:
            a = radians(rot_y)
            c = [(pivot[0] + (x - pivot[0]) * cos(a) + (z - pivot[2]) * sin(a), y,
                  pivot[2] - (x - pivot[0]) * sin(a) + (z - pivot[2]) * cos(a)) for x, y, z in c]
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (0, 4, 7, 3)):
            i = [self.v(c[k]) for k in f]
            self.d["idx"] += [i[0], i[1], i[2], i[0], i[2], i[3]]
        return self

    def plate_y(self, outline, y0, y1):
        """flat plate: convex outline (x, z), from y0 to y1."""
        a = [self.v((x, y0, z)) for x, z in outline]
        b = [self.v((x, y1, z)) for x, z in outline]
        n = len(outline)
        for k in range(1, n - 1):
            self.d["idx"] += [a[0], a[k], a[k + 1], b[0], b[k + 1], b[k]]
        for k in range(n):
            self.d["idx"] += [a[k], b[k], b[(k + 1) % n], a[k], b[(k + 1) % n], a[(k + 1) % n]]
        return self

    def cyl(self, p0, p1, r, n=24):
        ax = [p1[i] - p0[i] for i in range(3)]
        ln = sqrt(sum(a * a for a in ax))
        ax = [a / ln for a in ax]
        ref = (0, 0, 1) if abs(ax[2]) < 0.9 else (1, 0, 0)
        u = [ax[1] * ref[2] - ax[2] * ref[1], ax[2] * ref[0] - ax[0] * ref[2], ax[0] * ref[1] - ax[1] * ref[0]]
        ul = sqrt(sum(a * a for a in u))
        u = [a / ul for a in u]
        w = [ax[1] * u[2] - ax[2] * u[1], ax[2] * u[0] - ax[0] * u[2], ax[0] * u[1] - ax[1] * u[0]]

        def ring(p):
            return [self.v([p[i] + r * (cos(2 * pi * k / n) * u[i] + sin(2 * pi * k / n) * w[i]) for i in range(3)]) for k in range(n)]
        a, b = ring(p0), ring(p1)
        for k in range(n):
            self.d["idx"] += [a[k], a[(k + 1) % n], b[(k + 1) % n], a[k], b[(k + 1) % n], b[k]]
        for p in (p0, p1):
            rg, ci = ring(p), self.v(p)
            for k in range(n):
                self.d["idx"] += [ci, rg[k], rg[(k + 1) % n]]
        return self


def hardware(data, pack=P.REF_PACK):
    lz = data["geo"]["layout"]
    out = []
    mass = MP.compute(data)
    pk = next(p for p in mass["packs"] if p["name"] == pack)
    l, w, h, _ = P.PACKS[pack]
    zero = MP.tray_scale()[0]
    bx0 = zero + max(0, min(pk["front_mm"], P.BTRAY["l"] - 1.6 - l))
    bz = lz["bat_bottom"]
    out.append(M("Battery " + pack, (0.95, 0.76, 0.22), (0, 0, 140)).box(bx0, bx0 + l, -w / 2, w / 2, bz, bz + h))
    t = P.O4TRAY
    zo = P.FLOOR_Z + t["t"] + t["post"]
    x0 = t["x0"] + (t["l"] - P.O4["l"]) / 2
    out.append(M("DJI O4 Lite air unit", (0.25, 0.55, 0.98), (0, 0, 80)).box(x0, x0 + P.O4["l"], -P.O4["w"] / 2, P.O4["w"] / 2, zo, zo + P.O4["h"]))
    ex = P.BTRAY["x0"] + P.BTRAY["l"]
    out.append(M("ESC", (0.55, 0.25, 0.85), (0, 0, 70)).box(ex - 32, ex - 4, -8, 8, P.FLOOR_Z, P.FLOOR_Z + 5.5))
    cz, c = lz["cam_z"], P.CAM
    cam = M("O4 Lite camera", (0.15, 0.2, 0.45), (-60, 0, 0))
    cam.box(c["recess"], c["recess"] + c["d"], -c["w"] / 2, c["w"] / 2, cz - c["h"] / 2, cz + c["h"] / 2, rot_y=-c["tilt"], pivot=(0, 0, cz))
    out.append(cam)
    fz = P.FLOOR_Z + 1.2 + 4.0
    out.append(M("Flight controller Wing Mini", (0.25, 0.80, 0.45), (0, 0, 130)).box(P.FC["x0"], P.FC["x0"] + P.FC["l"], -P.FC["w"] / 2, P.FC["w"] / 2, fz, fz + P.FC["h"]))
    sv = M("Servos", (0.90, 0.35, 0.75), (0, 0, 60))
    sp = P.SERVO_POCKET
    for sg in (-1, 1):
        y0, y1 = sorted((sg * (sp["y0"] + 1.5), sg * (sp["y0"] + 21.5)))
        sv.box(sp["x0"] + 4, sp["x0"] + 24, y0, y1, lz["servo_floor"], lz["servo_floor"] + 8.3)
    out.append(sv)
    spar = M("Carbon spar 5 x 400", (0.25, 0.27, 0.30), (0, 0, -60))
    spar.cyl((P.SPAR["x"], -P.SPAR["half"], P.SPAR["z"]), (P.SPAR["x"], P.SPAR["half"], P.SPAR["z"]), P.SPAR["d"] / 2)
    out.append(spar)
    x1, zc = G.POD_X1, G.MOTOR_Z
    mot = M("Motor 1404 + 3 in prop", (0.10, 0.11, 0.13), (80, 0, 0))
    mot.cyl((x1 + 9, 0, zc), (x1 + 25, 0, zc), 9.0).cyl((x1 + 25, 0, zc), (x1 + 33, 0, zc), 2.5, n=12)
    for k in range(3):
        a = 2 * pi * k / 3 + pi / 2
        mot.cyl((x1 + 29, 0, zc), (x1 + 29 + 3 * sin(a) * 0, 37 * cos(a), zc + 37 * sin(a)), 3.0, n=8)
    out.append(mot)
    import flikwing as FW
    wl = M("Winglets (2 mm coroplast)", (0.20, 0.35, 0.75), (0, 0, 0))
    y0 = G.F + P.WINGLET["flange"]
    for sg in (-1, 1):
        a, b = sorted((sg * y0, sg * (y0 + P.WINGLET["sheet"])))
        wl.plate_y(FW.winglet_outline(), a, b)
    out.append(wl)
    return [m.d for m in out]


def main():
    with open(os.path.join(ROOT, "out", "parts.json")) as f:
        data = json.load(f)
    hw = hardware(data)
    with open(os.path.join(ROOT, "out", "hardware.json"), "w") as f:
        json.dump(hw, f, separators=(",", ":"))
    print("out/hardware.json: %d items" % len(hw))


if __name__ == "__main__":
    main()
