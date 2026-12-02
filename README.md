# FlikWing 483

A 3D-printable FPV flying wing built to the published numbers of the Alight Wing Flik: **483 mm span,
9.0 dm² wing area, 305 mm fuselage with motor, carbon spar through a central pod, a bay for digital video
and the SpeedyBee F405 Wing Mini, a NACA-ducted canopy**. Designed for the Bambu Lab A1 in LW-PLA and PLA,
with a battery tray and an upright tray for the DJI O4 Lite.

![FlikWing 483](docs/images/hero.png)

> **Not an official Flik and not an exact copy.** Alight Wing publishes the span, area, length and
> equipment of the Flik, but not its chords, sweep, airfoil or bay dimensions. The geometry here is this
> project's own, sized so that those published numbers match exactly. It is not affiliated with or endorsed
> by Alight Wing. If you want the real airframe, it is sold at [alightwing.com](https://alightwing.com/).

> **Status: untested design.** The CAD is complete and every part has been sliced with Bambu Studio for
> the A1, but nothing has been printed or flown yet. Weights come from the slicer, the centre of gravity
> is calculated. Treat the first build as a prototype.

| | Published Flik | FlikWing 483 |
|---|---|---|
| Wingspan | 483 mm | 483 mm |
| Wing area | 9.0 dm² | 9.0 dm² (the sweep is solved for it) |
| Fuselage length with motor | 305 mm | 305 mm |
| Material | EPP | LW-PLA (foaming PLA), PLA hard parts |
| Spar | carbon, through the fuselage | Ø5 × 400 mm carbon tube, through the pod |
| Motor | 1404 4800 kV | 1404 4800 kV, 3 in prop |
| Bay | digital units, F405 Wing Mini | O4 Lite upright tray, Wing Mini plate (20 and 25.5 mm) |
| Battery | 2S/3S Li-ion or 850–1100 mAh LiPo | battery tray with a 5 mm scale for each pack |
| Target weight | flies well at 280–300 g | ≈ 335 g with a 3S 1100 (≈ 37 g/dm²) |
| Centre of gravity | – | **145 mm behind the nose face** (two bumps on the underside) |
| Print time | – | ≈ 15 h on a Bambu Lab A1 |

## What is special about it

- **Vase-mode wings with built-in ribs** (method from AngelWing). The wing panels and winglets print in spiral
  vase mode as one unbroken line per layer. Ribs, the spar tube, key slots and the servo wire channel are
  formed by 0.12 mm slits. Every wing plate is checked twice: the CAD is sliced into layers and must give
  one closed loop per layer, then Bambu Studio's G-code is checked for interrupted and incomplete layers.
- **One carbon part.** A single Ø5 × 400 mm tube is the spar. Everything else is printed.
- **Keyed glue joints.** Printed joint keys locate every joint; parts only fit one way.
- **Elevons printed in place**, cut free along a groove after joining and hinged with printed TPU links.
- **Battery tray** – feet for the strap, side walls, front stop, strap slots and a 5 mm scale on the walls.
  The build guide gives the scale reading for a 3S 850, a 3S 1100 and a 2S 18650 pack.
- **Upright O4 Lite tray** – the air unit stands across the bay right behind the nose on four standoffs.
  It takes 13 mm of bay length instead of 35, which is what lets the battery sit far enough forward.
  Two intakes beside the camera blow straight onto it; the NACA duct and rear vents keep the rest of the bay cool.
- **Canopy that prints without support** – a 45° tent roof inside, front tongues, rear magnets.
- **Hard parts where it lands.** PLA nose with a recessed camera tilted up 15°, replaceable belly skid.

| Top view, X-ray | Electronics bay |
|---|---|
| ![X-ray](docs/images/xray.png) | ![Bay](docs/images/bay.png) |

| Battery tray, O4 Lite tray, FC plate | Exploded |
|---|---|
| ![Trays](docs/images/trays.png) | ![Exploded](docs/images/exploded.png) |

## Print it

Open the four Bambu Studio projects in [`projects/`](projects). Plates and settings are ready for the A1
with a 0.4 mm nozzle.

| Project | Content | Mode |
|---|---|---|
| `FlikWing_1_Wings_LW-PLA_spiral-vase.3mf` | Inner wings, outer wings, winglets (6 plates) | LW-PLA, spiral vase |
| `FlikWing_2_Body_LW-PLA_normal.3mf` | Body front and rear, canopy (3 plates) | LW-PLA, 1 wall + 3 % infill |
| `FlikWing_3_Hard-parts_PLA.3mf` | Nose; battery tray + O4 Lite tray + FC plate; skid, motor mount, horns; joint keys (4 plates) | PLA |
| `FlikWing_4_Hinge-links_TPU.3mf` | Hinge links (1 plate) | TPU |

The filament presets are Bambu PLA Aero, PLA Basic and TPU 95A. With another LW-PLA, change the filament
preset and keep the rest. **Print a 25 mm test of an inner wing first** to check the ribs and the spar fit.

The same parts are in [`out/stl/`](out/stl) as single STLs in print orientation, and in
[`out/step/`](out/step) as STEP.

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
| ESC | 20–30 A, 2–4S (e.g. a 30 A BLHeli "Bullet") |
| Motor / prop | 1404, 4800 kV, 3 in prop (tri-blade) |
| Battery | 3S 850–1100 mAh LiPo or 2S1P 18650 Li-ion, max. 80 × 38 × 24 mm |
| Servos | 2 × 4–5 g, max. 28.5 × 23.5 × 8.7 mm lying flat (EMAX ES9051 size) |
| Carbon | 1 tube Ø5 × 3 mm, 400 mm |
| Magnets | 4 × Ø5 × 2 mm (canopy) |
| Filament | ≈ 123 g LW-PLA, ≈ 39 g PLA, a few grams of TPU |

The full list with screws and glue is in the build guide.

## Repository layout

| Path | Content |
|---|---|
| `projects/` | Bambu Studio projects, sliced |
| `out/stl/` | STLs by material and print mode, in print orientation |
| `out/step/` | STEP files in flying position. The four wing panels are zipped; the full assembly is not included |
| `preview/` | `build.html` (build steps), `index.html` (assembly viewer) |
| `cad/` | Parametric CadQuery source: `geom.py` (planform, airfoil, pod), `flikwing_params.py` (hardware, layout), `flikwing.py` (parts), `massprops.py` (weight and CG) |
| `tools/` | Bambu projects, viewer, build steps, renders |
| `docs/images/` | Pictures used here |

## Rebuild from source

```bash
uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python cadquery vtk
```

```bash
.venv/bin/python cad/flikwing.py
```

```bash
.venv/bin/python tools/make_bambu_projects.py
```

```bash
.venv/bin/python cad/massprops.py && .venv/bin/python tools/hardware.py && .venv/bin/python tools/build_viewer.py && .venv/bin/python tools/build_steps.py && .venv/bin/python tools/render.py
```

Hardware sizes are in `cad/flikwing_params.py`; the planform in `cad/geom.py`. The build asserts that the
battery, the upright O4 Lite and the FC stack fit, that skins around the spar, servo and wire channel are at
least 1.2 mm, and checks every vase part layer by layer. `FW_ONLY=wing` builds and checks only the wing
(about 2 minutes); a full build takes about 4 minutes. `tools/make_bambu_projects.py` needs Bambu Studio
installed and checks every vase-mode layer in the G-code.

## Known limits

- Not printed and not flown. The airfoil is a custom reflexed section and the neutral point is a planform
  estimate; keep the CG at the marked point or slightly forward until it has flown.
- LW-PLA is heavier and more brittle than EPP: expect about 330 g ready to fly with a 3S 1100 pack, more than the
  EPP original. That is a wing loading around 37 g/dm² – launch it firmly.
- The O4 Lite and camera pockets are sized from published dimensions (30.5 × 30.5 × 5 mm board, 10.5 × 16.5 ×
  11.5 mm camera); measure yours first.
- Its look follows the published numbers, not the Flik's exact shape: the planform, the pod and the
  winglets are this project's own.
