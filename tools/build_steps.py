#!/usr/bin/env python3
"""Build preview/build.html: the illustrated step-by-step assembly guide (format from the AngelWing project).

Each step shows the real CAD parts: what is already built in grey, the parts added in this step in
colour, sliding into place, with labels.   Run after cad/flikwing.py:  .venv/bin/python tools/build_steps.py
"""
import json
import os
import sys
from math import sin, cos, pi, sqrt, radians

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "cad"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import geom as G  # noqa: E402
import flikwing_params as P  # noqa: E402
import massprops as MP  # noqa: E402
from hardware import M as HM  # noqa: E402

TEAL, BLUE, RED, DARK = (0.10, 0.75, 0.70), (0.30, 0.55, 1.0), (0.90, 0.15, 0.15), (0.20, 0.21, 0.25)
YEL, GRN, PINK = (0.95, 0.76, 0.22), (0.25, 0.80, 0.45), (0.90, 0.35, 0.75)


def M(name, color):
    m = HM(name, color)
    del m.d["material"], m.d["explode"]
    return m


def hinge(sg):
    a0, a1 = G.ELEVON
    p0 = (G.hinge_x(a0), sg * a0, G.surf(a0, G.hinge_x(a0), 1))
    p1 = (G.hinge_x(a1), sg * a1, G.surf(a1, G.hinge_x(a1), 1))
    return p0, p1


def extras(data):
    layout = data["geo"]["layout"]
    out = []
    kw, kl, kt = P.KEY["w"] / 2, P.KEY["l"] / 2, P.KEY["t"] / 2
    k = M("keys_nose", TEAL)
    for sg in (-1, 1):
        for ky, kz in P.NOSE_KEYS:
            k.box(G.X_NOSE - kl, G.X_NOSE + kl, sg * ky - kt, sg * ky + kt, kz - kw, kz + kw)
    out.append(k)
    k = M("keys_mid", TEAL)
    for ky in P.MID_KEYS_Y:
        z = G.zmid(abs(ky), P.X_MID)
        k.box(P.X_MID - kl, P.X_MID + kl, ky - kw, ky + kw, z - kt, z + kt)
    out.append(k)
    for sg, tag in ((1, "R"), (-1, "L")):
        k = M("keys_split_" + tag, TEAL)
        for x in list(P.SPLIT_KEYS_X) + [G.hinge_x(G.Y_SPLIT) + 12]:
            z = G.zmid(G.Y_SPLIT, x)
            k.box(x - kw, x + kw, sg * (G.Y_SPLIT - kl), sg * (G.Y_SPLIT + kl), z - kt, z + kt)
        out.append(k)
        kr = M("keys_root_" + tag, TEAL)
        for x in P.ROOT_KEYS_X:
            z = G.zmid(G.Y_ROOT, x)
            kr.box(x - kw, x + kw, sg * (G.Y_ROOT - kl), sg * (G.Y_ROOT + kl), z - kt, z + kt)
        out.append(kr)
        p0, p1 = hinge(sg)
        d = [p1[i] - p0[i] for i in range(3)]
        ln = sqrt(sum(a * a for a in d))
        h = [a / ln for a in d]
        hl = M("hinge_line_" + tag, RED)
        hl.cyl([p0[i] + (0, 0, 0.6)[i] for i in range(3)], [p1[i] + (0, 0, 0.6)[i] for i in range(3)], 0.9, n=8)
        for ae, pe in ((G.ELEVON[1], p1), (G.ELEVON[0], p0)):
            hl.cyl((pe[0], pe[1], pe[2] + 0.6), (G.te(ae), sg * ae, G.surf(ae, G.te(ae) - 1, 1) + 0.6), 0.9, n=8)
        out.append(hl)
        lk = M("hinge_links_" + tag, TEAL)
        for s0 in P.HINGE_S:
            s = s0 + 7 + P.HINGE_LINK["w"] / 2
            c = [p0[i] + h[i] * s for i in range(3)]
            lk.box(c[0] - 6.5, c[0] + 6.5, c[1] - 4.7, c[1] + 4.7, c[2] - 1.6, c[2] - 0.8)
        out.append(lk)
        sp = P.SERVO_POCKET
        sv = M("servo_" + tag, PINK)
        sv.box(sp["x0"] + 4, sp["x0"] + 24, sg * (sp["y0"] + 1.5), sg * (sp["y0"] + 21.5), layout["servo_floor"], layout["servo_floor"] + 8.3)
        ya = sg * (sp["y0"] + 23.0)
        zs = G.surf(P.HORN_Y, sp["x0"] + 8, 1)
        sv.box(sp["x0"] + 6, sp["x0"] + 10, ya - 1, ya + 1, layout["servo_floor"] + 4, zs + 9)
        out.append(sv)
        pr = M("pushrod_" + tag, DARK)
        hx = G.hinge_x(P.HORN_Y)
        pr.cyl((sp["x0"] + 8, ya, zs + 8), (hx, sg * P.HORN_Y, G.surf(P.HORN_Y, hx, 1) + 11.0), 0.8, n=8)
        out.append(pr)
    # electronics: same meshes as the viewer
    import hardware as HW
    names = {"Battery": "battery", "DJI O4 Lite air unit": "o4", "O4 Lite camera": "camera", "Flight controller": "fc",
             "Carbon spar": "spar", "Motor": "motor", "ESC": "esc"}
    for d in HW.hardware(data):
        for k, v in names.items():
            if d["name"].startswith(k):
                out.append(type("X", (), {"d": dict(name=v, color=d["color"], pos=d["pos"], idx=d["idx"])})())
    mg = M("magnets", DARK)
    for mx, my in P.MAGNETS:
        mg.cyl((mx, my, P.Z_CAN - 2.0), (mx, my, P.Z_CAN), 2.5, n=16)
    out.append(mg)
    cg = M("cg_marks", RED)
    for sg in (-1, 1):
        z = G.surf(60, G.X_CG, -1)
        cg.cyl((G.X_CG, sg * 60, z - 5), (G.X_CG, sg * 60, z + 0.5), 4.0, n=20)
    out.append(cg)
    return [m.d for m in out]


def wing(tag):
    return ["03_wing_inner_" + tag, "04_wing_outer_" + tag, "04c_winglet_cap_" + tag, "11_horn_" + tag, "11b_horn_plate_" + tag, "11c_servo_cover_" + tag,
            "keys_split_" + tag, "hinge_links_" + tag, "servo_" + tag, "pushrod_" + tag]


BODY = ["01_nose", "02a_body_front", "02b_body_rear", "keys_nose", "keys_mid", "spar", "13_belly_skid", "09_motor_cap", "10_motor_plate", "motor"]
BAY = ["camera", "07_o4_lite_tray", "o4", "esc", "06_battery_tray", "battery", "08_fc_plate", "fc"]
WINGS = wing("R") + wing("L") + ["keys_root_R", "keys_root_L"]


def steps(mass):
    out_each = round(P.SPAR["half"] - G.Y_ROOT)
    pk = {p["name"]: p for p in mass["packs"]}
    scale = "; ".join("%s: %d mm" % (n, p["front_mm"]) for n, p in pk.items())
    return [
        dict(title="Join the two body pieces",
             text="Glue two joint keys into the front piece, put glue on the face and push the rear piece on.",
             need=["Body FRONT + REAR (Body project, plates 1–2)", "2 joint keys", "Foam-safe CA"],
             base=["02a_body_front"], new={"02b_body_rear": (70, 0, 0), "keys_mid": (30, 0, 0)},
             cam=(248, 30, 520, (160, 0, 0)),
             labels=[("02a_body_front", "Body front"), ("02b_body_rear", "Body rear"), ("keys_mid", "2 joint keys")]),
        dict(title="Add the nose",
             text="Two joint keys beside the camera pocket, glue on the face, push the PLA nose on.",
             need=["Nose (Hard-parts project, plate 1)", "2 joint keys", "CA glue"],
             base=["02a_body_front", "02b_body_rear", "keys_mid"], new={"01_nose": (-60, 0, 0), "keys_nose": (-28, 0, 0)},
             cam=(212, 24, 480, (90, 0, 5)),
             labels=[("01_nose", "Nose (PLA)"), ("keys_nose", "2 joint keys")]),
        dict(title="Slide the carbon spar through",
             text="Push the 400 mm tube through the body until %d mm sticks out on each side, and glue it in the body." % out_each,
             need=["Carbon tube Ø5 × 3 × 400 mm", "CA glue"],
             base=["01_nose", "02a_body_front", "02b_body_rear"], new={"spar": (0, -240, 0)},
             cam=(222, 30, 860, (180, 0, 0)),
             labels=[("spar", "Carbon spar – %d mm out each side" % out_each)]),
        dict(title="Skid and motor",
             text="Glue the skid under the belly with UHU Por so it can be replaced. Thread the motor leads through the tunnel from the bay, "
                  "epoxy the motor cap into the square socket (notch up), screw the motor to the plate (4 × M2 × 4) and the plate to the cap (2 × M2 × 8).",
             need=["Skid, motor cap + plate (Hard-parts project, plate 3)", "1404 motor, 3 in prop", "Epoxy, UHU Por, screws"],
             base=["01_nose", "02a_body_front", "02b_body_rear", "spar"],
             new={"13_belly_skid": (0, 0, -55), "09_motor_cap": (40, 0, 0), "10_motor_plate": (70, 0, 0), "motor": (110, 0, 0)},
             cam=(52, -22, 680, (200, 0, 0)),
             labels=[("13_belly_skid", "Belly skid"), ("09_motor_cap", "Motor cap (glued)"), ("10_motor_plate", "Motor plate (screwed)"), ("motor", "Motor + prop")]),
        dict(title="Build each wing: panels and winglet",
             text="Glue three flat keys into the inner panel (two in the wing, one in the elevon) and push the outer panel on. The elevon is still "
                  "attached by its top skin, so everything lines up by itself. Then glue the tip cap into the open wing tip and the winglet (cut from 2 mm coroplast, UHU Por or hot glue) onto its flange. "
                  "Same for the left wing.",
             need=["Inner + outer wing (Wings project), winglet (Body project)", "3 joint keys per wing", "CA glue"],
             base=["03_wing_inner_R"],
             new={"04_wing_outer_R": (0, 60, 0), "keys_split_R": (0, 28, 0), "04c_winglet_cap_R": (0, 70, 0)},
             cam=(255, 38, 700, (220, 150, 5)),
             labels=[("03_wing_inner_R", "Inner wing"), ("04_wing_outer_R", "Outer wing"), ("keys_split_R", "3 keys"), ("04c_winglet_cap_R", "Tip cap (winglet sheet glues on)")]),
        dict(title="Cut the elevon free and hinge it",
             text="Cut through the top skin along the hinge with a sharp knife (the groove underneath guides the blade) and sand a 1 mm gap. At both "
                  "ends a 1.5 mm gap is printed in as a groove from below: cut the thin skin over it along both groove edges and the strip falls out. "
                  "Check that the elevon swings freely. Glue four TPU links into the elevon slots, then into the wing. Pierce the floor of the horn pocket with a 2 mm drill, push the horn's pin "
                  "through the elevon and glue the backing plate onto it from below.",
             need=["Sharp knife, 2 mm drill", "4 TPU hinge links per wing", "Pin horn + backing plate", "CA glue"],
             base=["03_wing_inner_R", "04_wing_outer_R", "04c_winglet_cap_R"],
             new={"hinge_line_R": (0, 0, 0), "hinge_links_R": (0, 0, 26), "11_horn_R": (0, 0, 36), "11b_horn_plate_R": (0, 0, -30)},
             cam=(300, 42, 600, (250, 135, 5)),
             labels=[("hinge_line_R", "Cut here"), ("hinge_links_R", "4 TPU links under the skin"), ("11_horn_R", "Pin horn"), ("11b_horn_plate_R", "Backing plate")]),
        dict(title="Servo and pushrod",
             text="Centre the servo first. Lay it flat in the pocket, arm pointing up, the output shaft at the outer end. Push the lead through the canal "
                  "until it comes out of the wing root. Fix with a few drops of hot glue and fit the pushrod. Then drop the PLA cover into the pocket: it sits "
                  "flush with the skin, the arm sticks out through its slot. Hold it with a strip of tape or a dot of UHU Por.",
             need=["5 g servo + 100 mm extension lead", "Pushrod Ø1.2 mm", "Servo cover (Hard-parts project, plate 3)", "Hot glue, tape"],
             base=["03_wing_inner_R", "04_wing_outer_R", "04c_winglet_cap_R", "11_horn_R"],
             new={"servo_R": (0, 0, 40), "pushrod_R": (0, 0, 26), "11c_servo_cover_R": (0, 0, 55)},
             cam=(250, 48, 480, (200, 110, 5)),
             labels=[("servo_R", "Servo"), ("pushrod_R", "Pushrod"), ("11_horn_R", "Horn"), ("11c_servo_cover_R", "Servo cover (slot for the arm)")]),
        dict(title="Glue on the wings",
             text="Glue three flat keys into each side of the body. Feed the servo lead through the slot in the body side into the bay. Put glue on the root "
                  "face and on the spar and slide the wing on until the root sits flat. Keep glue off the last 1.5 mm behind the hinge, so the elevon stays free.",
             need=["Both finished wings", "6 joint keys", "Medium CA glue"],
             base=BODY,
             new=dict([(n, (0, 95, 0)) for n in wing("R")] + [(n, (0, -95, 0)) for n in wing("L")] + [("keys_root_R", (0, 35, 0)), ("keys_root_L", (0, -35, 0))]),
             cam=(222, 26, 1050, (160, 0, 10)),
             labels=[("keys_root_R", "3 keys"), ("03_wing_inner_R", "Slide on and glue"), ("03_wing_inner_L", "Slide on and glue")]),
        dict(title="O4 Lite tray and camera",
             text="Push the camera into the nose pocket from behind until it sits 2 mm behind the face (15° uptilt is built in) and fix it with a drop of hot glue. "
                  "Turn the O4 Lite so that its camera connector faces forward, screw it onto the four posts of the flat tray (M2 × 5 self-tapping) and plug the "
                  "camera in: the cable runs straight back through the tunnel in the nose, with no bend at the connector. Stick the tray to the bay floor right "
                  "behind the nose with foam tape.",
             need=["O4 Lite tray (Hard-parts project, plate 2)", "DJI O4 Lite + camera", "4 × M2 × 5 screws, foam tape"],
             base=BODY + WINGS, new={"camera": (-50, 0, 0), "07_o4_lite_tray": (0, 0, 40), "o4": (0, 0, 65)},
             cam=(214, 46, 430, (60, 0, 0)),
             labels=[("camera", "Camera"), ("07_o4_lite_tray", "O4 Lite tray"), ("o4", "O4 Lite – connector forward")]),
        dict(title="ESC, battery deck and flight controller",
             text="Lay the ESC on the floor behind the O4 Lite, motor leads aft. Stand the battery deck over both: its skirts straddle the O4 tray and the ESC "
                  "and stand on the floor. Stick the skirts down. The FC plate goes behind the deck; screw the Wing Mini on (slots for 20 and 25.5 mm) and plug "
                  "in the servo leads. The battery sits on velcro with a strap through the slots over the ESC; set its front edge on the deck scale: " + scale + ".",
             need=["Battery deck + FC plate (plate 2)", "SpeedyBee F405 Wing Mini, receiver, ESC", "Velcro, 15 mm strap, foam tape"],
             base=BODY + WINGS + ["camera", "07_o4_lite_tray", "o4"],
             new={"esc": (0, 0, 40), "06_battery_tray": (0, 0, 75), "battery": (0, 0, 120), "08_fc_plate": (0, 0, 60), "fc": (0, 0, 95)},
             cam=(214, 42, 520, (90, 0, 5)),
             labels=[("esc", "ESC"), ("06_battery_tray", "Battery deck (5 mm scale)"), ("battery", "Battery"), ("08_fc_plate", "FC plate"), ("fc", "Wing Mini")]),
        dict(title="Canopy",
             text="Glue two Ø5 × 2 magnets into the rear bulkhead and two into the canopy (check polarity). The canopy hooks in at the front with its two tongues "
                  "and snaps down at the rear. Keep the NACA duct and the rear vents free.",
             need=["Canopy (Body project, plate 3)", "4 magnets Ø5 × 2"],
             base=BODY + WINGS + BAY, new={"magnets": (0, 0, 30), "05_canopy": (0, 0, 70)},
             cam=(222, 34, 560, (110, 0, 15)),
             labels=[("05_canopy", "Canopy – front first, then down"), ("magnets", "Magnets")]),
        dict(title="Balance it",
             text="Battery in, canopy on. Balance the model on two fingertips on the two bumps under the wing, %.0f mm behind the nose face. "
                  "Slide the battery on the tray to balance; never fly it tail-heavy." % G.X_CG,
             need=["Finished model"],
             base=BODY + BAY + ["05_canopy"] + WINGS, new={"cg_marks": (0, 0, -30)},
             cam=(214, -34, 900, (150, 0, 0)),
             labels=[("cg_marks", "CG bumps – %.0f mm from the nose face" % G.X_CG)]),
    ]


def main():
    with open(os.path.join(ROOT, "out", "parts.json")) as f:
        data = json.load(f)
    mass = MP.compute(data)
    parts = {}
    for p in data["parts"]:
        parts[p["name"]] = dict(color=[0.96, 0.62, 0.14], pos=p["pos"], idx=p["idx"])
    for d in extras(data):
        parts[d["name"]] = dict(color=d["color"], pos=d["pos"], idx=d["idx"])
    st = steps(mass)
    used = set()
    for s in st:
        for n in list(s["base"]) + list(s["new"]):
            assert n in parts, n
            used.add(n)
    out = []
    for n in sorted(used):
        p = parts[n]
        xs, ys, zs = p["pos"][0::3], p["pos"][1::3], p["pos"][2::3]
        out.append(dict(name=n, color=p["color"], pos=p["pos"], idx=p["idx"],
                        c=[round((min(a) + max(a)) / 2, 1) for a in (xs, ys, zs)], top=round(max(zs), 1)))
    js = [dict(title=s["title"], text=s["text"], need=s["need"], base=s["base"], new={k: list(v) for k, v in s["new"].items()},
               cam=[s["cam"][0], s["cam"][1], s["cam"][2], list(s["cam"][3])], labels=[list(l) for l in s["labels"]]) for s in st]
    with open(os.path.join(ROOT, "tools", "steps_template.html")) as f:
        html = f.read()
    html = html.replace("/*DATA*/null", json.dumps(dict(parts=out, steps=js), separators=(",", ":"), ensure_ascii=False))
    os.makedirs(os.path.join(ROOT, "preview"), exist_ok=True)
    with open(os.path.join(ROOT, "preview", "build.html"), "w") as f:
        f.write(html)
    print("preview/build.html  %.1f MB, %d steps, %d parts" % (len(html) / 1e6, len(js), len(out)))


if __name__ == "__main__":
    main()
