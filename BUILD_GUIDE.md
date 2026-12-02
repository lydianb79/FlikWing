# FlikWing 483 – print & build guide

Printable replica of the Alight Wing Flik: 483 mm span, pusher, DJI O4 Lite inside the pod, SpeedyBee F405 Wing
Mini, 1404 motor, balanced for a Tattu 3S 750 (58 × 31 × 21 mm). The planform, pod and elevon/winglet layout were
measured from photos of a real Flik; the airfoil is this project's own. Sized for the Bambu Lab A1 (256 × 256 × 256 mm).
Unofficial, for your own use.

> **Status: untested design.** The CAD is complete and every part has been sliced with Bambu Studio for
> the A1 (the vase-mode wings print as one unbroken line with the full outline on every layer). Nothing
> has been printed or flown yet. Weights come from the slicer; the CG is calculated. Print the test
> piece in section 3 first and treat the first flights as test flights.

| | |
|---|---|
| Wingspan | 483 mm over the winglets |
| Length (nose tip to prop nut) | 306 mm |
| Wing area | 7.8 dm² (8.3 dm² with the pod nose) |
| Chord at the pod / tip, sweep | 207 / 106 mm, leading edge 32.7°, trailing edge 10.2° |
| Estimated flying weight | ≈ 300 g with a Tattu 3S 750 (printed parts ≈ 142 g), ≈ 38 g/dm² |
| **Centre of gravity** | **139 mm behind the nose tip** (two bumps on the underside, 60 mm either side of the centre line) |

**Visual build steps:** open `preview/build.html` for the 12 assembly steps as 3D views – each step
shows the parts being added, sliding into place, with labels. This document is the reference text.

## 1. Files

| Folder | Content |
|---|---|
| `projects/` | **Four Bambu Studio projects for the A1 with plates and settings ready** – start here |
| `out/stl/<material>/` | The same parts as single STLs, sorted by material and print mode, **already in print orientation** |
| `out/step/` | All parts in flying position |
| `out/winglet_template.dxf` | 1:1 cutting template for the winglets |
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
| `FlikWing_1_Wings_LW-PLA_spiral-vase` | 1 | Inner wing RIGHT | 1 h 24 | 11.7 g |
|  | 2 | Inner wing LEFT | 1 h 24 | 11.7 g |
|  | 3 | Outer wing RIGHT | 1 h 01 | 7.7 g |
|  | 4 | Outer wing LEFT | 1 h 01 | 7.7 g |
| `FlikWing_2_Body_LW-PLA_normal` | 1 | Body FRONT | 2 h 52 | 21.8 g |
|  | 2 | Body REAR | 3 h 03 | 24.0 g |
|  | 3 | Canopy | 2 h 41 | 23.8 g |
|  | 4 | Winglet tip caps | 22 min | 2.1 g |
|  | 5 | OPTIONAL printed winglets (+10 g) | 1 h 02 | 12.2 g |
| `FlikWing_3_Hard-parts_PLA` | 1 | Nose (15 % infill) | 38 min | 12.0 g |
|  | 2 | Battery tray + O4 Lite tray + FC plate | 36 min | 10.8 g |
|  | 3 | Skid, motor mount, horns | 43 min | 14.7 g |
|  | 4 | 18 joint keys | 20 min | 5.6 g |
| `FlikWing_4_Hinge-links_TPU` | 1 | 10 hinge links | 12 min | 1.2 g |

About 16 hours of printing in total (without the optional plate), including the A1's own start routine.

Baked into every project: Bambu Lab A1, 0.4 mm nozzle, **Textured PEI plate**, the A1's own start routine, and
Bambu's filament presets **PLA Aero** (220 °C, flow 0.6, fan 60–80 %, bed 65 °C), **eSUN PLA+** for the hard parts (220 °C, bed 65 °C; pick *Bambu PLA Tough+* instead if that is your PLA+)
and **TPU 95A** (230 °C, bed 45 °C). These are Bambu's tuned values for exactly these filaments, and the weights in
this guide come from them. **If you use another LW-PLA, change only the filament preset** (see section 3) and keep
everything else.

All tall parts are turned with their long, stiff side along Y, because the A1 moves its bed along Y.
Do not re-arrange or auto-orient them.

### LW-PLA, spiral vase mode – `out/stl/LW-PLA-VASE/` (4 prints)

These are the wings. Do not scale, cut or modify them: the internal ribs, the spar tube and the key
slots only work because every layer is one closed line. Print **one part per plate**.

| File | Size on bed (mm) | Height | Notes |
|---|---|---|---|
| `03_wing_inner_R`, `03_wing_inner_L` | 199 × 15 | 84 | Stands on the root. Elevon printed in place |
| `04_wing_outer_R`, `04_wing_outer_L` | 160 × 11 | 84 | Stands on the split face. Elevon printed in place. The top (the wing tip) stays open: the tip cap closes it |

### LW-PLA, normal mode – `out/stl/LW-PLA/`

| File | Size on bed (mm) | Height | Notes |
|---|---|---|---|
| `02a_body_front` | 144 × 52 | 130 | Stands on the nose joint face |
| `02b_body_rear` | 144 × 42 | 126 | Stands on the joint face |
| `05_canopy` | 193 × 98 | 21 | Rim down, 1 wall. The roof is a 45° tent inside, no support needed |
| `04c_winglet_cap_R`, `_L` | 106 × 8 | 8 | Flange down, plug up |
| `04d_winglet_printed_*_optional` | 116 × 70 | 8 | **Optional**: the whole winglet printed (1.2 mm plate). About 8 g heavier than coroplast, and further aft |

### PLA – `out/stl/PLA/`

| File | Print | Notes |
|---|---|---|
| `01_nose` | 1 | Stands on the nose face. Crash bumper: 2 walls, 15 % infill |
| `06_battery_tray` | 1 | Battery deck. Stands on its two skirts; the deck bridges 32 mm between them (no support). 5 mm scale on the wall tops |
| `07_o4_lite_tray` | 1 | Flat, posts up. **PETG is better** – the O4 Lite runs hot |
| `08_fc_plate` | 1 | Flat, posts up. Diagonal slots take 20 × 20 to 25.5 × 25.5 mm |
| `09_motor_cap`, `10_motor_plate` | 1 + 1 | PETG is safer next to the motor |
| `11_horn_R`, `11_horn_L` | 1 + 1 | Pin horns. Lie flat (one profile), so the layers run along the arm. PETG or nylon if you have it |
| `11b_horn_plate_R`, `_L` | 1 + 1 | Backing plates for the horn pins, flat |
| `11c_servo_cover_R`, `_L` | 1 + 1 | Servo covers. Flat underside down; the top is the wing skin. Slot for the servo arm |
| `12_joint_key_x16` | **18** | 8 × 16 × 2 mm, flat. 16 needed |
| `13_belly_skid` | 1 | 1 mm shell. PLA, or TPU for more grip and less noise |

### TPU – `out/stl/TPU/`

| File | Print | Notes |
|---|---|---|
| `14_hinge_link_x8` | **10** | 9.4 × 13 × 0.8 mm, flat. 8 needed. Strips of thin fibre tape also work |

### Winglets – not printed

Cut two winglets from **2 mm coroplast** (or 3 mm Depron) with `out/winglet_template.dxf` (1:1, mm; print it at
100 % or load it into a cutter). Mirror one. About 2.3 g each in coroplast.

## 3. Print settings

### LW-PLA spiral vase (wing panels)

| Setting (Bambu Studio) | Value |
|---|---|
| Spiral vase | **On** |
| Slice gap closing radius (Quality → Precision) | **0.001 mm** – the rib slits are only 0.12 mm wide and the default of 0.049 closes them |
| Bottom shell layers | 3 |
| Layer height / line width | 0.24 mm / 0.42 mm |
| Filament preset | Bambu PLA Aero: 220 °C, flow ratio 0.6, part cooling 60–80 % (baked in) |
| Other LW-PLA (e.g. colorFabb LW-PLA) | 240–250 °C (foaming range), flow ≈ 0.50–0.55, part cooling 0–20 % – calibrate |
| Bed | 65 °C, Textured PEI plate (glue stick for the tall wing panels) |
| Speed | 40 mm/s outer wall, acceleration 2000–3000 mm/s² |
| Brim | 5 mm outer brim |

How it works: each rib is a 0.12 mm slit running from the underside up to 0.8 mm below the top skin.
The nozzle follows the skin, turns in along one side of the slit and back out along the other, which
leaves a double-wall rib. The spar tube, the key slots and the servo wire channel are connected to the outside
in the same way. You will see the rib lines on the underside. The top skin is unbroken except for a hairline
from the servo pocket to the root (the wire channel).

**Test piece first.** Slice `03_wing_inner_R` and print only the first 25 mm. Check that the ribs are
there, that the spar tube is round and takes the carbon tube, and that the two beads of each rib have
fused. If ribs are missing, the gap closing radius is still at its default.

Calibration (only needed for another LW-PLA, or if your wings come out much heavier than the weights in section 8):
print a single-wall cube and lower the flow ratio until the wall measures 0.45–0.50 mm. Use that flow for all LW-PLA parts.

### LW-PLA normal mode (body, canopy, tip caps)

1 wall, 2 top / 2 bottom layers, 3 % gyroid infill, 8 mm brim, outer wall 40 mm/s, acceleration limited
to 3000 mm/s², "avoid crossing walls" on, seam at the back. Canopy: 5 mm brim. Tip caps and printed winglets:
2 walls, 3 top/bottom, 15 % infill. The body is printed as two pieces of 130 and 126 mm so that no tall foam part
has to survive the moving bed. These parts string more than the wings; clean them up with a knife.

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
| ESC | 20–30 A, 2–4S, max. 8 mm thick and 30 mm wide | Lies on the floor under the battery deck, behind the O4 Lite |
| Motor | 1404, 4800 kV | Mount takes M2 on 9 × 9 up to 12 × 12 mm |
| Prop | 3 in tri-blade (e.g. Avan Mini 3 in) | Pusher: mount it so it blows backwards |
| Battery | Tattu 3S 750 mAh (58 × 31 × 21 mm, 68 g) | The deck takes up to 62 × 32 × 22 mm. Position: section 7 |
| Servos | 2 × 4–5 g (EMAX ES9051 size: 28.5 × 23.5 × 8.7 mm lying flat, with ears) | 2 × 100 mm extension leads |
| Receiver | ELRS nano or similar | |

### Hardware

| Item | Qty |
|---|---|
| Carbon tube Ø5 × 3 mm, **400 mm** (main spar – the only carbon part) | 1 |
| Coroplast 2 mm (or Depron 3 mm), 2 × 120 × 75 mm (winglets) | 1 sheet |
| Magnets Ø5 × 2 mm (canopy) | 4 |
| M2 × 4 mm screws (motor to plate) | 4 |
| M2 × 8 mm self-tapping screws (plate to cap) | 2 |
| M2 × 5 mm self-tapping screws (O4 Lite to its tray) | 4 |
| M2 × 5 mm self-tapping screws (FC to plate) | 4 |
| Steel pushrod Ø1.2 mm, ≈ 90 mm with Z-bends | 2 |
| Clear tape, 19–25 mm (leading edges; optional top hinge) | ≈ 1.2 m |
| Velcro strap 15 × 150 mm, adhesive velcro, foam tape | 1 set |
| Glue: medium CA (foam safe), UHU Por (skid, winglets), 5-min epoxy for the motor cap | |

## 5. Assembly

Dry-fit every step before gluing.

### Body

1. **Body.** Glue two flat keys into the front piece (left and right of the bay), add glue to the face
   and push the rear piece on.
2. **Nose.** Two flat keys beside the camera pocket, glue on the face, push the PLA nose on.
3. **Spar.** Slide the 400 mm tube through until 128 mm sticks out each side and glue it in the body.
4. **Skid.** Glue the belly skid under the centre line with UHU Por so it can be replaced.
5. **Motor.** Pull the motor leads from the bay through the tunnel to the tail. Epoxy the motor cap into the
   square socket, notch up. Screw the motor to the motor plate from behind (4 × M2 × 4), then the plate to the
   cap (2 × M2 × 8). The prop turns behind the straight inner trailing edge: check that it clears.

### Wings (do both sides)

6. **Join the panels.** Glue two flat keys into the wing and one into the elevon of the inner panel. Add glue to
   the face and push the outer panel on. The elevon is still attached to the wing by its top skin at this point,
   so everything lines up by itself.
7. **Tip cap and winglet.** Put CA on the plug of the tip cap and push it into the open wing tip until the flange
   sits flat. Glue the coroplast winglet onto the flange with UHU Por or hot glue (CA does not hold on PP), standing
   upright, its long edge along the tip.
8. **Cut the elevon free.**
   - **Hinge line:** on the top surface, cut through the skin along the hinge line with a sharp knife – the V-groove
     underneath guides the blade. Sand the two top edges until there is a gap of about 1 mm (that gap is the
     up-throw; the V-groove gives the down-throw).
   - **Both ends:** each end of the elevon already has a **1.5 mm gap** printed in, as a groove from below that only
     the 0.8 mm top skin bridges. Turn the wing over, run the knife along both edges of the groove through that skin,
     and the 1.5 mm strip falls out. The trailing edge is already notched there. The gaps are square to the hinge
     axis, not to the wing, so a deflecting elevon end slides past its neighbour instead of swinging into it; they
     look very slightly slanted, which is correct. The inner gap is 1 mm from the root, so the elevon stays clear of
     the body; the outer gap leaves a 10 mm fixed strip at the tip for the winglet.
   - Check that each elevon swings freely through ±30° before you fit the hinge links.
9. **Hinge.** Glue four TPU links into the slots in the elevon (directly under the top skin), then into the
   matching slots in the wing. The bevel under the hinge gives the down-travel. A strip of tape along the top
   works instead of, or as well as, the links.
10. **Horn.** The elevon has a pin-shaped pocket on top, 10 mm behind the hinge; its floor is left closed so the
    vase print stays one line. Pierce the floor with a 2 mm drill or a knife until the pin of the horn goes through
    and sticks out about 1.6 mm underneath. Put CA on the pin and the base bar, push the horn in (arm forward, holes
    straight above the hinge line), and push the backing plate onto the pin from below until it sits on the elevon.
    The pin, the pocket walls and the backing plate share the load, as on the moulded pin horns.
11. **Servo.** Centre it with a servo tester. Lay it flat in the pocket with the arm pointing up, straight ahead of
    the horn. Push the lead through the channel until it comes out of the root – it is an 8.6 × 3.6 mm slot, so a
    standard servo plug passes. Fix the servo with a few drops of hot glue. Mount the arm on the output shaft (at the
    outer end of the pocket) pointing up, and hook up the pushrod.
11b. **Servo cover.** Drop the PLA cover into the pocket opening: its flat underside rests on the servo and its top is
    flush with the wing skin. The servo arm sticks out through the 24 × 6 mm slot, with room to swing either way and for
    either servo orientation. Hold the cover with a strip of clear tape or a dot of UHU Por, so it comes off again.
12. **Leading edge.** Run a strip of clear tape along the leading edge of both panels. The skin is a
    single foamed wall and this is what stops dents.

### Gluing on the wings

13. Glue three flat keys into each side of the body.
14. Feed the servo lead through the slot in the side of the body into the bay.
15. Put medium CA on the root face and on the spar, then slide the wing onto the spar and keys until the
    root sits flat against the body. Keep glue off the last 1.5 mm behind the hinge so the elevon stays
    free. Hold it for a minute and check that both wings sit at the same angle seen from the front.

## 6. Electronics installation – the O4 Lite inside

Order in the bay from the nose: camera → **O4 Lite tray** on the floor with the **battery deck** over it (ESC behind
the O4, also under the deck) → FC plate. Nothing sits on top of the canopy.

![Trays](docs/images/trays.png)

1. **Camera.** Push the O4 Lite camera into the nose pocket from behind until its front sits about 2 mm
   **behind** the nose tip, and fix it with hot glue. The pocket is tilted up 15° and is 10.9 × 16.9 mm;
   sources disagree on the exact camera size, so measure yours first (`CAM` in `cad/flikwing_params.py`).
2. **O4 Lite tray.** The O4 Lite has its camera connector on one side of the board. **Turn the air unit (in 90° steps
   on the square hole pattern) so that this side faces forward, towards the nose.** Screw it onto the four 1.5 mm posts
   (M2 × 5 self-tapping) and plug the camera in. The cable then runs straight back from the camera through the tunnel
   in the nose, with no bend at the connector and no load on it. Stick the tray to the floor right behind the nose with
   foam tape; the notch in its front edge leaves room for the plug.
3. **ESC and battery deck.** Lay the ESC on the floor behind the O4 tray, motor leads aft. Stand the battery deck over
   both: its two side skirts straddle the O4 tray and the ESC and stand on the floor; stick them down with foam tape.
   Power and antenna leads of the O4 and the ESC leads go out through the windows in the skirts. The deck is closed over
   the O4 Lite, so the pack is shielded from its heat. The strap runs through the slot pair over the ESC.
   The deck lifts off to reach the O4 Lite.
4. **Flight controller.** Screw the Wing Mini onto the FC plate (diagonal slots for 20 and 25.5 mm) and stick the
   plate to the floor behind the battery deck. Receiver beside it, servo leads in. Extend the motor leads to reach
   from the ESC to the tail (about 22 cm).
5. **Antennas.** O4 antenna out through a rear canopy vent or along the bay wall; receiver antenna
   flat under one wing, away from the spar.
6. **Canopy.** Glue two Ø5 × 2 magnets into the rear bulkhead and two into the canopy (check polarity). The canopy
   hooks in at the front with its two tongues and snaps down at the rear.

**Cooling.** The two intakes beside the camera open straight into the tunnel formed by the deck, its skirts and the
floor: the air passes over and under the O4 Lite (it stands on 1.5 mm posts), then over the ESC, and leaves behind the
deck towards the four vents over the flight controller. The NACA duct in the canopy roof, where the original has it,
ventilates the space above the battery. Keep the intakes, the tunnel and the vents free of wires. On the ground there
is no airflow: do not leave the air unit powered for more than a minute or two without a fan.

## 7. Centre of gravity and battery position

- **CG: 139 mm behind the nose tip**, marked by the two bumps on the underside 60 mm either side of the
  centre line. Balance on two fingertips on the bumps, battery in, canopy on.
- Usable range for first flights: 135–141 mm. Never further back than 143 mm.
- The battery deck has a 5 mm scale moulded into its wall tops (long notch every 10 mm, 0 = inside of the front
  stop). Put the **front edge of the pack** at this reading:

  | Pack | Weight | Front edge on the scale | Nose weight | Flying weight | Wing loading |
  |---|---|---|---|---|---|
  | 3S 750 LiPo (Tattu) (58 mm long) | 68 g | 8 mm | – | ≈ 300 g | ≈ 38 g/dm² |
  | 3S 650 LiPo (57 mm long) | 58 g | 0 mm (against the stop) | 2 g | ≈ 292 g | ≈ 37 g/dm² |

  These come from the calculated weights; your build will differ by a few millimetres. Balance it and slide the
  pack. If a pack must go further forward than 0, add the nose weight shown (a bit of lead or steel glued into the
  nose); do not fly it tail-heavy.
- Elevons: **start neutral, no up-reflex.** The airfoil is reflexed and the wing has 2° washout.
- INAV mixer: start with pitch 60 %, roll 40 %. The elevons are big (up to half the tip chord): keep the throws small.
- Check that the elevons move the right way in MANUAL and that stabilisation corrects the right way in
  ANGLE before the first launch.
- Launch: level or slightly nose-up throw at ≈ 70 % throttle, or INAV auto-launch.

## 8. Estimated weights

| Group | g |
|---|---|
| Nose (PLA) | 12 |
| Body front + rear, canopy (LW-PLA) | 70 |
| Wing panels (4), vase mode | 39 |
| Winglet tip caps | 2 |
| Battery deck, O4 Lite tray, FC plate | 8 |
| Skid, motor mount, horns, joint keys, hinge links | 12 |
| **Printed total** | **≈ 142** |
| Electronics (O4 Lite, Wing Mini, ESC, servos), motor, prop, spar, coroplast winglets, screws, glue, tape | 90 |
| Battery (Tattu 3S 750) | 68 |
| **Flying weight** | **≈ 300** |

Printed weights are Bambu Studio's filament figures with the Bambu PLA Aero / eSUN PLA+ presets. Because the
battery sits ahead of the CG, weight saved behind the CG counts double.

Run `.venv/bin/python cad/massprops.py` for the full table and the battery positions it implies.
Weigh your printed wings: an inner panel should be about 12 g, an outer panel about 8 g. Much more means the
LW-PLA is not foaming enough.

### Making it lighter still

| Option | Saves | Effect on the CG |
|---|---|---|
| Lighter motor (1204–1303, 11–13 g) instead of the 1404 (≈ 20 g) | 7–9 g | Strongly nose-heavier: the pack moves further back on the scale. Less top speed |
| Carbon tube Ø4 × 2.5 mm instead of Ø5 × 3 mm (`SPAR` in `cad/flikwing_params.py`) | ≈ 3 g | Slightly nose-heavier. Less stiff |
| Depron winglets instead of coroplast | ≈ 3 g | Nose-heavier |
| Tune the LW-PLA: a well-foamed print (flow 0.45–0.50) weighs 10–20 % less than the slicer figure | 10–20 g | Wings and body are mostly behind the CG: nose-heavier |

Do not save weight in the nose: it is the only printed part well ahead of the CG, and weight taken from there
has to go back in as nose weight.

## 9. What to check on your own parts

- Vase-mode test piece (section 3) before printing all four wing panels.
- Camera pocket and O4 Lite size against your units, and that the camera cable reaches the forward-facing connector.
- Mounting pattern of your flight controller (plate takes M2 at 20 and 25.5 mm).
- Your battery's size: the deck takes up to 62 × 32 × 22 mm.
- Motor bolt pattern (slots cover 9 × 9 to 12 × 12 mm, M2) and that the 3 in prop clears the trailing edge.
- The airfoil is a custom reflexed section and the neutral point is a planform estimate. Keep the CG at the
  bumps or slightly forward until it has flown.

## 10. How the shape was measured

The underside photo (`reference/photos/4.jpg`) shows the black foam against grey concrete, so the outline can be
separated automatically. Its width is the 483 mm span; with that scale the nose-to-motor length comes out at
300 mm, which agrees with the published 305 mm with prop nut. From it: leading edge 32.7°, trailing edge 10.2°,
straight inner trailing edge at 272 mm, pod widths every few millimetres, tip chord, elevon hinge line. The pod's
height (about 57 mm, two thirds above the wing) comes from the front photo. `tools/photo_overlay.py` draws the model
over the photo to check it (`docs/images/photo_overlay.png`).

## 11. What came from the AngelWing project

- Vase-mode wings with slit ribs, keyhole spar tube and 45° lead-ins on every slot; elevons printed in place,
  V-groove for the knife, TPU hinge links under the top skin.
- Cutting tools are copies of the wing moved down, never a second loft (two lofts differ by the skin thickness).
- STL export with an absolute chord tolerance of 0.015 mm (the default is coarser than the skin over a rib).
- Two checks on every vase part: a CAD slice (one loop per layer) and Bambu Studio's own G-code (no interrupted
  layer, full outline on every layer). On this wing the second check found faults the first one missed.
- Tall foam parts are split (body front/rear, inner/outer wing) and turned with their long side along the A1's Y axis.
- Bambu Studio projects are written by a script and then sliced by Bambu Studio itself.
- Gap closing radius 0.001 mm for vase mode; PLA nose and skid where it lands; keyed glue joints everywhere.

New here: the shape measured from photos, the O4 Lite tray under a straddling battery deck (camera connector forward,
cooling tunnel), the 5 mm battery scale, the tip cap that closes the open vase tip and carries a flat winglet, the
canopy that prints without support, and a check that every loft survives a boolean (stations closer than ~2 mm
silently break them).
