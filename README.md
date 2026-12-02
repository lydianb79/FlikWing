# FlikWing 483

A 3D-printable replica of the Alight Wing **Flik** FPV flying wing: 483 mm span, pusher, DJI O4 Lite inside the
pod, a 1404 motor and a Tattu 3S 750. Designed for the Bambu Lab A1 in LW-PLA and PLA, with vase-mode wings, a
battery deck and a tray that keep the O4 Lite inside the fuselage.

![FlikWing 483](docs/images/hero.png)

> **Unofficial.** The shape was measured from photographs of a real Flik (`reference/photos/`, scaled by the
> 483 mm span). It is not affiliated with or endorsed by Alight Wing, and it is for your own use. The original EPP
> airframe is sold at [alightwing.com](https://alightwing.com/).

> **Status: untested design.** The CAD is complete and every part has been sliced with Bambu Studio for
> the A1, but nothing has been printed or flown yet. Weights come from the slicer, the centre of gravity
> is calculated. Treat the first build as a prototype.

| | Flik (published / measured) | FlikWing 483 |
|---|---|---|
| Wingspan | 483 mm | 483 mm over the winglets |
| Length with motor | 305 mm | 306 mm |
| Leading / trailing edge sweep | 33° / 10° (photo) | 32.7° / 10.2° |
| Chord at the pod / tip | 211 / 113 mm (photo) | 207 / 106 mm |
| Wing area | 9.0 dm² published, 8.3 dm² measured in plan | 7.8 dm² wing, 8.3 dm² with the pod nose |
| Spar | carbon, through the fuselage | Ø5 × 400 mm carbon tube, through the pod |
| Motor / ESC | 1404 4800 kV, 30 A | 1404 4800 kV, 3 in prop, 20–30 A ESC |
| Video | DJI O3/O4 | DJI O4 Lite, **inside** the pod |
| Flying weight | flies well at 280–300 g | ≈ 300 g with a Tattu 3S 750 (≈ 38 g/dm²) |
| Centre of gravity | – | **139 mm behind the nose tip** (two bumps on the underside) |
| Print time | – | ≈ 16 h on a Bambu Lab A1 |

The red line is the model's planform drawn over the underside photo of the real Flik:

![Model over photo](docs/images/photo_overlay.png)

## What is special about it

- **The Flik's shape, printable.** Blended oval pod, 33° swept wing, straight inner trailing edge with the prop in
  the notch, big elevons with an unswept hinge, flat winglets, NACA duct in the canopy, camera in the nose centre.
- **O4 Lite inside, not on top.** The air unit lies flat on a tray on the floor right behind the nose, turned so its
  camera connector faces forward: the camera cable runs straight back with no bend at the connector.
- **Battery deck over it.** The deck carries the pack on a 5 mm scale and stands on two skirts that straddle the O4
  Lite and the ESC. Deck, skirts and floor form a cooling tunnel fed by two intakes beside the camera.
  This puts the heavy parts forward: the light 3S 750 balances with no nose weight.
- **Vase-mode wings with built-in ribs** (method from AngelWing). Ribs, the spar tube, key slots and the servo wire
  channel are 0.12 mm slits, so every layer prints as one unbroken line. Every wing plate is checked twice: in CAD,
  and in Bambu Studio's own G-code (no interrupted and no incomplete layer).
- **Flat winglets like the original.** A light printed tip cap closes the open vase tip; the winglet is cut from
  2 mm coroplast with a DXF template (or printed, about 8 g heavier).
- **Pin horns with backing plates**, like the usual moulded ones: the pin goes through the elevon, the plate clamps it from below.
- **Flush PLA servo covers** with a slot for the servo arm.
- **Keyed glue joints, elevons printed in place, a canopy that prints without support, PLA nose and skid.**

| Top view, X-ray | Electronics bay |
|---|---|
| ![X-ray](docs/images/xray.png) | ![Bay](docs/images/bay.png) |

| Battery deck, O4 Lite tray, FC plate | Exploded |
|---|---|
| ![Trays](docs/images/trays.png) | ![Exploded](docs/images/exploded.png) |

## Print it

Open the four Bambu Studio projects in [`projects/`](projects). Plates and settings are ready for the A1
with a 0.4 mm nozzle.

| Project | Content | Mode |
|---|---|---|
| `FlikWing_1_Wings_LW-PLA_spiral-vase.3mf` | Inner wings, outer wings (4 plates) | LW-PLA, spiral vase |
| `FlikWing_2_Body_LW-PLA_normal.3mf` | Body front and rear, canopy, winglet tip caps, optional printed winglets (5 plates) | LW-PLA, 1 wall + 3 % infill |
| `FlikWing_3_Hard-parts_PLA.3mf` | Nose; battery deck + O4 Lite tray + FC plate; skid, motor mount, horns, servo covers; joint keys (4 plates) | PLA+ |
| `FlikWing_4_Hinge-links_TPU.3mf` | Hinge links (1 plate) | TPU |

Baked in: Bambu Lab A1, 0.4 mm nozzle, Textured PEI plate, the A1's own start routine, and Bambu's presets
PLA Aero (220 °C, flow 0.6) for the foam parts, eSUN PLA+ for the hard parts and TPU 95A. With another LW-PLA, change the filament
preset and keep the rest. **Print a 25 mm test of an inner wing first** to check the ribs and the spar fit.

The same parts are in [`out/stl/`](out/stl) as single STLs in print orientation, and in
[`out/step/`](out/step) as STEP. The winglet cutting template is `out/winglet_template.dxf` (1:1, mm).

## Build it

- **[Visual build steps](preview/build.html)** – 12 steps as interactive 3D views. Download the repository
  and open the file in a browser.
- **[3D assembly viewer](preview/index.html)** – explode, X-ray, hide parts.
- **[BUILD_GUIDE.md](BUILD_GUIDE.md)** – print settings, parts list, assembly text, electronics, CG and setup.

## What you need

| Item | Spec |
|---|---|
| Video | DJI O4 Air Unit Lite |
| Flight controller | SpeedyBee F405 Wing Mini (20 × 20 or 25.5 × 25.5 mm) + receiver |
| ESC | 20–30 A, 2–4S, max. 8 × 30 mm cross-section (e.g. a 30 A BLHeli "Bullet") |
| Motor / prop | 1404, 4800 kV, 3 in prop (tri-blade) |
| Battery | Tattu 3S 750 mAh (58 × 31 × 21 mm, 68 g); the deck takes up to 62 × 32 × 22 mm |
| Servos | 2 × 4–5 g, max. 28.5 × 23.5 × 8.7 mm lying flat (EMAX ES9051 size) |
| Carbon | 1 tube Ø5 × 3 mm, 400 mm |
| Winglets | 2 mm coroplast (or 3 mm Depron), about 120 × 75 mm per side, UHU Por or hot glue (CA does not hold on PP) |
| Magnets | 4 × Ø5 × 2 mm (canopy) |
| Filament | ≈ 111 g LW-PLA, ≈ 38 g PLA, a few grams of TPU |

The full list with screws and glue is in the build guide.

## Repository layout

| Path | Content |
|---|---|
| `projects/` | Bambu Studio projects, sliced |
| `out/stl/` | STLs by material and print mode, in print orientation |
| `out/step/` | STEP files in flying position. The four wing panels are zipped; the full assembly is not included |
| `out/winglet_template.dxf` | 1:1 cutting template for the sheet winglets |
| `preview/` | `build.html` (build steps), `index.html` (assembly viewer) |
| `cad/` | Parametric CadQuery source: `geom.py` (measured planform, airfoil, pod), `flikwing_params.py` (hardware, layout), `flikwing.py` (parts), `massprops.py` (weight and CG) |
| `tools/` | Bambu projects, viewer, build steps, renders, photo overlay |
| `reference/photos/` | The photos of the real Flik the shape was measured from |
| `docs/images/` | Pictures used here |

## Rebuild from source

```bash
uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python cadquery vtk scipy
```

```bash
.venv/bin/python cad/flikwing.py
```

```bash
.venv/bin/python tools/make_bambu_projects.py
```

```bash
.venv/bin/python cad/massprops.py && .venv/bin/python tools/hardware.py && .venv/bin/python tools/build_viewer.py && .venv/bin/python tools/build_steps.py && .venv/bin/python tools/render.py && .venv/bin/python tools/photo_overlay.py
```

The measured planform and pod are in `cad/geom.py`, hardware sizes in `cad/flikwing_params.py`. The build asserts
that the battery, the O4 Lite under the deck and the FC stack fit, that skins around the spar, servo and wire
channel are at least 1.2 mm, that no hinge link touches the horn pocket or the split keys, and checks every vase
part layer by layer. `FW_ONLY=wing` builds and checks only the wing (about 2 minutes); a full build takes about
4 minutes. `tools/make_bambu_projects.py` needs Bambu Studio installed and checks every vase-mode layer in the G-code.

## Known limits

- Not printed and not flown. The airfoil is a custom reflexed section (the original's is not known); the wing is
  a little thicker than the EPP original so that the vase-mode ribs and the spar fit. The neutral point is a
  planform estimate: keep the CG at the bumps or slightly forward until it has flown.
- The pod's side profile is estimated from the front and side photos; the plan view matches the underside photo.
- LW-PLA is more brittle than EPP: tape the leading edges, and expect to reprint a nose or a wing after a hard crash.
- The O4 Lite and camera pockets are sized from published dimensions (30.5 × 30.5 × 5 mm board, 10.5 × 16.5 ×
  11.5 mm camera); measure yours first.
