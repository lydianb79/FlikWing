"""Mass + centre-of-gravity estimate from out/parts.json, the hardware list and the battery packs.

For every pack in PACKS it prints where the pack must sit on the battery tray to hit the target CG,
read on the 5 mm scale moulded into the tray walls (0 = front stop).

Print model (estimates, weigh your own parts):
  LW-PLA-VASE : spiral vase, 1 wall, no infill; rib slits count as two walls (wing panels, winglets)
  LW-PLA      : 1 wall at ~50 % flow (foamed) + 3 % gyroid infill (body pieces, canopy)
  PLA         : nose 2 walls + 15 % infill; small parts ~70 % solid
Once the parts have been sliced, the Bambu Studio figures in SLICED replace the estimates.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geom as G  # noqa: E402
import flikwing_params as P  # noqa: E402

LW_WALL = 0.4 * 0.50 * 1.24 / 10      # g per cm2 of surface
LW_INFILL = 0.03 * 0.50 * 1.24        # g per cm3 of enclosed volume
PLA = 1.24

_o4x = P.O4TRAY["x0"] + P.O4TRAY["l"] / 2
_fcx = P.FC["x0"] + P.FC["l"] / 2
# name, grams, x position (mm from the nose face)
HARDWARE = [
    ("O4 Lite camera", 3.0, 8),
    ("O4 Lite air unit + antenna", 6.0, _o4x),
    ("SpeedyBee F405 Wing Mini + receiver + wiring", 16.0, _fcx),
    ("ESC 30 A + leads (under the battery deck)", 7.0, P.BTRAY["x0"] + P.BTRAY["l"] - 17),
    ("2 servos 5 g + extension leads", 12.0, P.SERVO_POCKET["x0"] + P.SERVO["l"] / 2),
    ("CF spar tube 5x3x400", 7.8, P.SPAR["x"]),
    ("Motor 1404 4800 kV with leads", 20.0, G.POD_X1 + 17),
    ("Prop 3 in tri-blade + nut", 2.2, G.POD_X1 + 30),
    ("Screws, magnets, pushrods", 5.0, 205),
    ("Glue, tape, velcro, strap", 6.0, 150),
    ("2 winglets cut from 2 mm coroplast", 4.5, G.te(G.F) - 25),
]

# filament weights reported by Bambu Studio for the sliced projects (filled in by tools/make_bambu_projects.py)
SLICED_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out", "sliced_weights.json")


def sliced():
    if os.path.exists(SLICED_PATH):
        with open(SLICED_PATH) as f:
            return json.load(f)
    return {}


def part_mass(r, sl):
    n = r["name"]
    base = n[:-2] if n.endswith(("_L", "_R")) else n
    for key in (n, base):
        if key in sl:
            return sl[key]
    if r["material"] == "LW-PLA-VASE":
        return r["area_cm2"] * LW_WALL
    if r["material"] == "TPU":
        return r["volume_cm3"] * 1.2
    if r["material"] == "LW-PLA":
        return r["area_cm2"] * LW_WALL + r["volume_cm3"] * LW_INFILL
    if "nose" in n:
        return r["area_cm2"] * 0.08 * PLA + r["volume_cm3"] * 0.15 * PLA
    return r["volume_cm3"] * 0.70 * PLA


def count(name):
    """parts printed several times carry their count in the name (_x14)."""
    if "_x" in name:
        try:
            return int(name.rsplit("_x", 1)[1])
        except ValueError:
            pass
    return 1


def tray_scale():
    """x of the scale zero (inside face of the tray's front stop) and the longest travel."""
    return P.BTRAY["x0"] + 1.6, P.BTRAY["l"] - 1.6


def compute(data):
    sl = sliced()
    rows = [(r["name"], part_mass(r, sl) * count(r["name"]), r["cx"]) for r in data["report"] if "optional" not in r["name"]]
    printed = sum(m for _, m, _ in rows)
    items = rows + HARDWARE
    m0 = sum(m for _, m, _ in items)
    mom0 = sum(m * x for _, m, x in items)
    x_cg = data["geo"]["x_cg"]
    x_np = data["geo"]["x_np"]
    zero, travel = tray_scale()
    packs = []
    for name, (l, w, h, g) in P.PACKS.items():
        total = m0 + g
        centre = (x_cg * total - mom0) / g                 # pack centre needed for the target CG
        front = centre - l / 2 - zero                      # front edge on the tray scale
        fits = 0 <= front <= travel - l
        ballast = 0.0
        if front < 0:                                      # tail heavy even with the pack against the stop
            c0 = zero + l / 2
            ballast = (mom0 + g * c0 - x_cg * total) / (x_cg - 4.0)    # nose weight in the nose (x ~ 4)
        packs.append(dict(name=name, grams=g, auw=round(total + max(ballast, 0)), front_mm=round(front), fits=fits,
                          nose_ballast_g=round(max(ballast, 0), 1),
                          loading=round((total + max(ballast, 0)) / data["geo"]["area_dm2"], 1)))
    return dict(rows=[[n, round(m, 1), round(x)] for n, m, x in items], printed=round(printed, 1), dry=round(m0, 1),
                x_cg=x_cg, x_np=x_np, packs=packs, sliced=bool(sl))


if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(root, "out", "parts.json")) as f:
        d = json.load(f)
    r = compute(d)
    for n, m, x in r["rows"]:
        print("%-46s %6.1f g  @ %4d mm" % (n, m, x))
    print("printed %.1f g, dry (no battery) %.1f g, CG target %.1f mm, NP %.1f mm, weights from %s" % (
        r["printed"], r["dry"], r["x_cg"], r["x_np"], "the slicer" if r["sliced"] else "the estimate"))
    for p in r["packs"]:
        print("  %-20s %4d g  AUW %4d g  %4.1f g/dm2  front edge at %3d mm on the tray scale %s%s" % (
            p["name"], p["grams"], p["auw"], p["loading"], p["front_mm"], "" if p["fits"] else "(OUT OF RANGE)",
            "  + %.1f g nose weight" % p["nose_ballast_g"] if p["nose_ballast_g"] else ""))
