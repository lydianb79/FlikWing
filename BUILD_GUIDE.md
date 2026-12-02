# FlikWing 483 – print & build guide

Printable FPV flying wing, 483 mm span, pusher, for the DJI O4 Lite, a SpeedyBee F405 Wing Mini, a 1404
motor and a 3S 850–1100 LiPo or 2S 18650 pack. Built to the published numbers of the Alight Wing Flik (span, area,
fuselage length, equipment); the shape itself is this project's own. Sized for the Bambu Lab A1 (256 × 256 × 256 mm).

> **Status: untested design.** The CAD is complete and every part has been sliced with Bambu Studio for
> the A1 (the vase-mode wings print as one unbroken line with the full outline on every layer). Nothing
> has been printed or flown yet. Weights come from the slicer; the CG is calculated. Print the test
> piece in section 3 first and treat the first flights as test flights.

| | |
|---|---|
| Wingspan | 483 mm |
| Fuselage length (nose face to prop nut) | 305 mm; the wing tips end 23 mm further back |
| Wing area | 9.0 dm² |
| Root / tip chord, sweep | 224 / 175 mm, leading edge 20.8°, trailing edge 9° |
| Estimated flying weight | ≈ 335 g with a 3S 1100 pack (printed parts ≈ 155 g), ≈ 37 g/dm² |
| **Centre of gravity** | **145 mm behind the nose face** (two bumps on the underside) |

**Visual build steps:** open `preview/build.html` for the 12 assembly steps as 3D views – each step
shows the parts being added, sliding into place, with labels. This document is the reference text.

## 1. Files

| Folder | Content |
|---|---|
| `projects/` | **Four Bambu Studio projects for the A1 with plates and settings ready** – start here |
| `out/stl/<material>/` | The same parts as single STLs, sorted by material and print mode, **already in print orientation** |
| `out/step/` | All parts in flying position |
| `preview/build.html` | **Step-by-step visual assembly guide** (12 steps) |
| `preview/index.html` | 3D assembly viewer (explode, X-ray, hide parts) |
| `cad/` | Parametric source. Change a number in `cad/flikwing_params.py`, then run `.venv/bin/python cad/flikwing.py` |
| `tools/make_bambu_projects.py` | Rebuilds and re-slices the four projects and checks every vase layer |

## 2. Parts to print

### Bambu Studio projects (`projects/`)

Open a project, pick a plate, print. Settings are baked in for the A1 with a 0.4 mm nozzle; every
plate has already been sliced once by Bambu Studio. Times and weights are the slicer's.

| Project | Plate | Content | Time | Filament |
|---|---|---|---|---|
| `FlikWing_1_Wings_LW-PLA_spiral-vase` | 1 | Inner wing RIGHT | 1 h 57 | 17.7 g |
|  | 2 | Inner wing LEFT | 1 h 57 | 17.7 g |
|  | 3 | Outer wing RIGHT | 1 h 32 | 13.9 g |
|  | 4 | Outer wing LEFT | 1 h 32 | 13.9 g |
|  | 5 | Winglet RIGHT | 32 min | 4.7 g |
|  | 6 | Winglet LEFT | 32 min | 4.7 g |
| `FlikWing_2_Body_LW-PLA_normal` | 1 | Body FRONT | 1 h 48 | 15.9 g |
|  | 2 | Body REAR | 1 h 51 | 17.1 g |
|  | 3 | Canopy | 1 h 44 | 17.1 g |
| `FlikWing_4_Hinge-links_TPU` | 1 | 10 hinge links | 6 min | 1.3 g |
| `FlikWing_3_Hard-parts_PLA` | 1 | Nose (15 % infill) | 23 min | 10.2 g |
|  | 2 | Battery tray + O4 Lite tray + FC plate | 32 min | 12.7 g |
|  | 3 | Skid, motor mount, horns | 25 min | 9.7 g |
|  | 4 | 22 joint keys | 17 min | 6.8 g |

About 15 hours of printing in total.

The filament presets are Bambu PLA Aero, Bambu PLA Basic and Bambu TPU 95A: **if you use another LW-PLA,
change the filament preset** (temperature and flow) and keep everything else.

All tall parts are turned with their long, stiff side along Y, because the A1 moves its bed along Y.
Do not re-arrange or auto-orient them.

### LW-PLA, spiral vase mode – `out/stl/LW-PLA-VASE/` (6 prints)

These are the wings. Do not scale, cut or modify them: the internal ribs, the spar tube and the key
slots only work because every layer is one closed line. Print **one part per plate**.

| File | Size on bed (mm) | Height | Notes |
|---|---|---|---|
| `03_wing_inner_R`, `03_wing_inner_L` | 229 × 22 | 94 | Stands on the root. Elevon printed in place |
| `04_wing_outer_R`, `04_wing_outer_L` | 209 × 17 | 96 | Stands on the split face. Elevon printed in place |
| `04c_winglet_R`, `04c_winglet_L` | 182 × 41 | 47 | Stands on the joint face, leans 42°. The top 5 mm print slightly rounded: the slanted tip is thinner than one line there, so the slicer leaves the trailing corner out. Close the open tip with a drop of CA or a strip of tape |

### LW-PLA, normal mode – `out/stl/LW-PLA/` (3 prints)

| File | Size on bed (mm) | Height | Notes |
|---|---|---|---|
| `02a_body_front` | 40 × 92 | 130 | Stands on the nose joint face |
| `02b_body_rear` | 35 × 92 | 120 | Stands on the joint face |
| `05_canopy` | 172 × 62 | 16 | Rim down, 2 walls. The roof is a 45° tent inside, no support needed |

### PLA – `out/stl/PLA/`

| File | Print | Notes |
|---|---|---|
| `01_nose` | 1 | Stands on the nose face. Crash bumper: 2 walls, 15 % infill |
| `06_battery_tray` | 1 | Flat, feet down. 5 mm scale on the wall tops |
| `07_o4_lite_tray` | 1 | Lies on its back plate, posts up. **PETG is better** – the O4 Lite runs hot |
| `08_fc_plate` | 1 | Flat, posts up. Diagonal slots take 20 × 20 to 25.5 × 25.5 mm |
| `09_motor_cap`, `10_motor_plate` | 1 + 1 | PETG is safer next to the motor |
| `11_horn_R`, `11_horn_L` | 1 + 1 | Flat |
| `12_joint_key_x20` | **22** | 8 × 16 × 2 mm, flat. 20 needed |
| `13_belly_skid` | 1 | 1 mm shell. PLA, or TPU for more grip and less noise |

### TPU – `out/stl/TPU/`

| File | Print | Notes |
|---|---|---|
| `14_hinge_link_x8` | **10** | 9.4 × 13 × 0.8 mm, flat. 8 needed. Strips of thin fibre tape also work |

## 3. Print settings

### LW-PLA spiral vase (wings and winglets)

| Setting (Bambu Studio) | Value |
|---|---|
| Spiral vase | **On** |
| Slice gap closing radius (Quality → Precision) | **0.001 mm** – the rib slits are only 0.12 mm wide and the default of 0.049 closes them |
| Bottom shell layers | 3 |
| Layer height / line width | 0.24 mm / 0.42 mm |
| Nozzle temperature | 240–250 °C (foaming range – calibrate) |
| Flow ratio | ≈ 0.50–0.55 once foaming (calibrate) |
| Bed | 55–60 °C, textured PEI, glue stick |
| Speed | 30–40 mm/s outer wall |
| Part cooling | 0–20 % |
| Brim | 5 mm outer brim |

How it works: each rib is a 0.12 mm slit running from the underside up to 0.8 mm below the top skin.
The nozzle follows the skin, turns in along one side of the slit and back out along the other, which
leaves a double-wall rib. The spar tube, the key slots and the servo wire channel are connected to the outside
in the same way. You will see the rib lines on the underside. The top skin is unbroken except for a hairline
from the servo pocket to the root (the wire channel) and two over the winglet keys.

**Test piece first.** Slice `03_wing_inner_R` and print only the first 25 mm. Check that the ribs are
there, that the spar tube is round and takes the carbon tube, and that the two beads of each rib have
fused. If ribs are missing, the gap closing radius is still at its default.

Calibration: print a single-wall cube at 250 °C and lower the flow ratio until the wall measures
0.45–0.50 mm. Use that flow for all LW-PLA parts.

### LW-PLA normal mode (body, canopy)

1 wall, 2 top / 2 bottom layers, 3 % gyroid infill, 8 mm brim, outer wall 40 mm/s, acceleration limited
to 3000 mm/s², "avoid crossing walls" on, seam at the back. Canopy: 2 walls, 5 mm brim. The body is printed
as two pieces of 130 and 120 mm so that no tall, thin foam part has to survive the moving bed. These parts
string more than the wings; clean them up with a knife.

### PLA and TPU

| Part | Walls | Top/bottom | Infill |
|---|---|---|---|
| Nose | 2 | 3 | 15 % gyroid |
| Trays, FC plate, skid, horns, keys | 3 | 4 | 100 % (all thin) |
| Motor cap, motor plate | 3 | 4 | 35 % |
| TPU hinge links | 2 | 2 | 100 %, slow |

## 4. Parts list

### Electronics

| Item | Spec | Notes |
|---|---|---|
| Video | DJI O4 Air Unit Lite | 30.5 × 30.5 × 5 mm board, M2 on 25.5 × 25.5 mm; camera 10.5 × 16.5 × 11.5 mm |
| Flight controller | SpeedyBee F405 Wing Mini | Plate takes 20 × 20 and 25.5 × 25.5 mm, M2. Stack up to 14 mm high |
| ESC | 20–30 A, 2–4S | Sits behind the FC |
| Motor | 1404, 4800 kV | Mount takes M2 on 9 × 9 up to 12 × 12 mm |
| Prop | 3 in tri-blade (e.g. Avan Mini 3 in) | Pusher: mount it so it blows backwards |
| Battery | 3S 850–1100 mAh LiPo or 2S1P 18650 | Up to 80 × 38 × 24 mm. Position: section 7 |
| Servos | 2 × 4–5 g (EMAX ES9051 size: 28.5 × 23.5 × 8.7 mm lying flat, with ears) | 2 × 100 mm extension leads |
| Receiver | ELRS nano or similar | |

### Hardware

| Item | Qty |
|---|---|
| Carbon tube Ø5 × 3 mm, **400 mm** (main spar – the only carbon part) | 1 |
| Magnets Ø5 × 2 mm (canopy) | 4 |
| M2 × 4 mm screws (motor to plate) | 4 |
| M2 × 8 mm self-tapping screws (plate to cap) | 2 |
| M2 × 5 mm self-tapping screws (O4 Lite to its tray) | 4 |
| M2 × 5 mm self-tapping screws (FC to plate) | 4 |
| Steel pushrod Ø1.2 mm, ≈ 90 mm with Z-bends | 2 |
| Clear tape, 19–25 mm (leading edges; optional top hinge) | ≈ 1.2 m |
| Velcro strap 15 × 150 mm, adhesive velcro, foam tape | 1 set |
| Glue: medium CA (foam safe), UHU Por, 5-min epoxy for the motor cap | |

## 5. Assembly

Dry-fit every step before gluing.

### Body

1. **Body.** Glue two flat keys into the front piece (left and right of the bay), add glue to the face
   and push the rear piece on.
2. **Nose.** Two flat keys beside the camera pocket, glue on the face, push the PLA nose on.
3. **Spar.** Slide the 400 mm tube through until 154 mm sticks out each side and glue it in the body.
4. **Skid.** Glue the belly skid under the centre line with UHU Por so it can be replaced.
5. **Motor.** Pull the motor leads from the bay through the tunnel to the tail. Epoxy the motor cap into the
   square socket, notch up. Screw the motor to the motor plate from behind (4 × M2 × 4), then the plate to the
   cap (2 × M2 × 8). The prop turns in the notch of the trailing edge: check that it clears.

### Wings (do both sides)

6. **Join the panels.** Glue two joint keys upright into the top of the inner panel and one flat key
   into its elevon. Add glue to the face and push the outer panel on. The elevon is still attached to
   the wing by its top skin at this point, so everything lines up by itself.
7. **Winglet.** Two flat keys, glue the joint face.
8. **Cut the elevon free.** On the top surface, cut through the skin along the hinge line with a
   sharp knife – the V-groove underneath guides the blade. At both ends, cut across the chord from the
   end of the groove to the small notch in the trailing edge; the inner notch is 1.5 mm from the root,
   so the elevon stays clear of the body. Sand the two top edges until there is a gap of about 1 mm.
9. **Hinge.** Glue four TPU links into the slots in the elevon (directly under the top skin), then into the
   matching slots in the wing. The bevel under the hinge gives the down-travel. A strip of tape along the top
   works instead of, or as well as, the links.
10. **Horn.** Glue the horn into the pocket in the elevon, holes forward, above the hinge line.
11. **Servo.** Centre it with a servo tester. Lay it flat in the pocket with the arm pointing up. Push the lead
    through the channel until it comes out of the root – it is an 8.6 × 3.6 mm slot, so a standard servo plug
    passes. Fix the servo with a few drops of hot glue.
12. **Leading edge.** Run a strip of clear tape along the leading edge of both panels. The skin is a
    single foamed wall and this is what stops dents.

### Gluing on the wings

13. Glue three flat keys into each side of the body.
14. Feed the servo lead through the slot in the side of the body into the bay.
15. Put medium CA on the root face and on the spar, then slide the wing onto the spar and keys until the
    root sits flat against the body. Keep glue off the last 1.5 mm behind the hinge so the elevon stays
    free. Hold it for a minute and check that both wings sit at the same angle seen from the front.

## 6. Electronics installation – the two trays

Order in the bay from the nose: camera → **O4 Lite tray** → **battery tray** → FC plate → ESC.

![Trays](docs/images/trays.png)

1. **Camera.** Push the O4 Lite camera into the nose pocket from behind until its front sits about 2 mm
   **behind** the nose face, and fix it with hot glue. The pocket is tilted up 15° and is 10.9 × 16.9 mm;
   sources disagree on the exact camera size, so measure yours first (`CAM` in `cad/flikwing_params.py`).
2. **O4 Lite tray.** Screw the air unit onto the four 3 mm posts on the back of the tray (M2 × 5 self-tapping),
   lay the camera cable through the slot and the window in the back plate and plug it in. Stick the foot to
   the bay floor with foam tape, back plate against the nose. The two intakes beside the camera blow straight
   through the window onto the board. The board stands across the bay, so it only takes 13 mm of bay length.
3. **Battery tray.** Stick it to the floor behind the O4 tray, front stop forward, with foam tape or velcro. The
   strap runs under the tray between its two feet and up through the slots.
4. **Flight controller.** Screw the Wing Mini onto the FC plate (diagonal slots for 20 and 25.5 mm) and stick the
   plate to the floor behind the battery tray. Receiver beside it, ESC behind it, servo leads in.
5. **Antennas.** O4 antenna out through the rear canopy vent or along the bay wall; receiver antenna
   flat under one wing, away from the spar.
6. **Canopy.** Glue two Ø5 × 2 magnets into the rear bulkhead and two into the canopy (check polarity). The canopy
   hooks in at the front with its two tongues and snaps down at the rear.

**Cooling.** Air enters through the two slots beside the camera and through the NACA duct in the canopy roof,
crosses the O4 Lite, runs back along the battery and leaves through the four vents over the flight controller.
Keep the intakes, the window in the O4 tray and the vents free of wires. On the ground there is no airflow:
do not leave the air unit powered for more than a minute or two without a fan.

## 7. Centre of gravity and battery position

- **CG: 145 mm behind the flat nose face**, marked by the two bumps on the underside 40 mm either side of the
  centreline. Balance on two fingertips on the bumps, battery in, canopy on.
- Usable range for first flights: 141–147 mm. Never further back than 149 mm.
- The battery tray has a 5 mm scale moulded into its wall tops (long notch every 10 mm, 0 = inside of the front
  stop). Put the **front edge of the pack** at this reading:

  | Pack | Weight | Front edge on the scale | Nose weight | Flying weight | Wing loading |
  |---|---|---|---|---|---|
  | 3S 850 LiPo (60 mm long) | 75 g | 0 mm (against the stop) | ≈ 6 g | ≈ 320 g | ≈ 36 g/dm² |
  | 3S 1100 LiPo (72 mm long) | 95 g | 1 mm | – | ≈ 335 g | ≈ 37 g/dm² |
  | 2S1P 18650 Li-ion (68 mm long) | 100 g | 7 mm | – | ≈ 340 g | ≈ 38 g/dm² |

  These come from the calculated weights; your build will differ by a few millimetres. Balance it and slide the
  pack. If a pack must go further forward than 0, add the nose weight shown (a bit of lead or steel glued into the
  nose); do not fly it tail-heavy.
- Elevons: **start neutral, no up-reflex.** The airfoil is reflexed and the wing has 2° washout.
- INAV mixer: start with pitch 60 %, roll 40 %.
- Check that the elevons move the right way in MANUAL and that stabilisation corrects the right way in
  ANGLE before the first launch.
- Launch: level or slightly nose-up throw at ≈ 70 % throttle, or INAV auto-launch.

## 8. Estimated weights

| Group | g |
|---|---|
| Nose (PLA) | 10 |
| Body front + rear, canopy (LW-PLA) | 50 |
| Wing panels (4) and winglets (2), vase mode | 73 |
| Battery tray, O4 Lite tray, FC plate | 9 |
| Skid, motor mount, horns, joint keys, hinge links | 13 |
| **Printed total** | **≈ 155** |
| Electronics (O4 Lite, Wing Mini, ESC, servos), motor, prop, spar, screws, glue, tape | 85 |
| Battery (3S 1100) | 95 |
| **Flying weight** | **≈ 335** |

Printed weights are Bambu Studio's filament figures with the Bambu PLA Aero / PLA Basic presets. Because the
battery sits ahead of the CG, weight saved behind the CG counts double.

Run `.venv/bin/python cad/massprops.py` for the full table and the battery positions it implies.
Weigh your printed wings: an inner panel should be about 18 g, an outer panel about 14 g. Much more means the
LW-PLA is not foaming enough.

## 9. What to check on your own parts

- Vase-mode test piece (section 3) before printing all six wing parts.
- Camera pocket and O4 Lite size against your units.
- Mounting pattern of your flight controller (plate takes M2 at 20 and 25.5 mm).
- Your battery's size: the tray takes up to 80 × 38 × 24 mm.
- Motor bolt pattern (slots cover 9 × 9 to 12 × 12 mm, M2) and that the 3 in prop clears the notch.
- The airfoil is a custom reflexed section and the neutral point is a planform estimate. Keep the CG at the
  bumps or slightly forward until it has flown.

## 10. What came from the AngelWing project

This build reuses what AngelWing worked out, so the same problems are not solved twice:

- Vase-mode wings with slit ribs, keyhole spar tube and 45° lead-ins on every slot; elevons printed in place,
  V-groove for the knife, TPU hinge links under the top skin.
- Cutting tools are copies of the wing moved down, never a second loft (two lofts differ by the skin thickness).
- STL export with an absolute chord tolerance of 0.015 mm (the default is coarser than the skin over a rib).
- Two checks on every vase part: a CAD slice (one loop per layer) and Bambu Studio's own G-code (no interrupted
  layer, full outline on every layer). On this wing the second check found a slit that the first one missed.
- Tall foam parts are split (body front/rear, inner/outer wing) and turned with their long side along the A1's Y axis.
- Bambu Studio projects are written by a script and then sliced by Bambu Studio itself, so the file in
  `projects/` is one Bambu Studio wrote and has already sliced.
- Gap closing radius 0.001 mm for vase mode; PLA nose and skid where it lands; keyed glue joints everywhere.

New here: the upright O4 Lite tray, the battery tray with its scale, the canopy that prints without support,
the camera tilt, a symmetric section through the winglet bend (a reflexed one is cut into two islands by the
slanted layers), and a check that every loft survives a boolean (stations closer than ~2 mm silently break them).
