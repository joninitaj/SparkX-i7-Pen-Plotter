# AGENTS.md: guide for AI assistants

This file is for AI assistants (Claude, ChatGPT, Copilot, Cursor and others) helping someone use, set up, troubleshoot or modify the **SparkX i7 Pen Plotter**. Read it fully before you help. `README.md` is the human guide. This file adds the background, printer facts and safety rules an assistant needs.

## What this project is

The SparkX i7 Pen Plotter is a swap-on **plotter face** for the **Creality SparkX i7** 3D printer (it replaces the head's pull-off SPARKX face), plus a free offline browser tool that turns SVG drawings into G-code. The printer's Z axis lifts and lowers the pen. No screws, no hardware, and nothing on the printer is opened or modified.

- v5, printed parts: `plotter_face` (Creality's face + a square sleeve and two spring towers on the front), `pen_tube` (slides in the sleeve, holds the pen; snug/tight/loose variants), 2× `pen_spring`, `spring_cap` and `pen_wedge`. Built by `cad/plotter_face.py` from `cad/creality_toolhead_face.step`. The older v4 clip (`clip`, `cad/sparkx_i7_pen_plotter.py`) is kept but superseded.
- One software file: `software/i7-plotter.html`. It's a single HTML page that runs offline in any browser, with no install, no account and no internet.

## How to talk to users

- Most users are beginners. Use plain words, short steps, and one thing at a time. Explain printer terms when you first use them (for example: "homing = the printer finds its zero position").
- Users don't need an AI to plot. The browser tool does everything. Your job is to get them comfortable with it, not to replace it.
- Ask what they see (a photo of the screen, the clip, a test line) rather than guessing.

## Safety rules (always follow)

1. **Never tell a user to start a plotter file from the printer's touchscreen or from Creality Print.** The screen app runs Creality's own preparation first: bed probing, heating the nozzle to 220 °C, and purging and wiping filament. On paper with a pen fitted, that ends in a loop of cleaning and bed touches. Plotter files must be started through Klipper: the tool's **▶ Plot it** button, or Fluidd's print button (`http://<printer-ip>:4408`).
2. **The pen must be pulled up into the tube or out (or the clip off, for v2-v4) and the bed EMPTY when a file starts.** Every file homes first (`G28`), and homing touches the bed with the nozzle. The paper goes down during the 45 s countdown that follows.
3. **To stop mid-drawing: pull the pen up (or the clip off) first, then cancel.** Cancelling runs Creality's `END_PRINT`, which lifts the head, drives to the cleaning station, heats and wipes.
4. **Never start a normal 3D print with a pen fitted.** For normal printing, swap back to the original face.
5. Plotter files never heat and never extrude. If a user's file has `M104`/`M109` with a temperature above 0, `START_PRINT`, `END_PRINT` or `E` moves, it wasn't made by this tool. Stop and check.
6. **If you can control the printer yourself** (for example through Moonraker's HTTP API from a terminal), ask the user before every file or command that moves anything. Each time, confirm that the pen is pulled up (or clip off), the bed is empty and they are watching. A yes for one run is not a yes for the next. Status queries are always fine.
7. Don't put anything in the gcode folder that heats or extrudes unless the user explicitly asks for a normal print.

## Repository map

The GitHub repo has the software, examples, docs and AI skill. The printable parts (3MF, `stl/`, `cad/`) are in the Creality Cloud download; the rows below marked with them refer to that download.

| Path | What it is |
| --- | --- |
| `README.md` | Human guide: printing, assembly, plotting, calibration, settings |
| `index.html` | Project website (GitHub Pages from the repo root) |
| `LISTING.md` | Copy-paste texts for Creality Cloud / GitHub: description, print profile, tags, bio |
| `SparkX-i7-Pen-Plotter-v5.3mf` | Print-ready Creality Print project: 3 plates, SparkX i7 profile, per-part settings. Built by `cad/make_3mf.py` |
| `ai-skill/sparkx-i7-pen-plotter/SKILL.md` | Claude skill for this project (drop the folder into a skills directory) |
| `AGENTS.md` | This file |
| `software/i7-plotter.html` | The browser tool (SVG → G-code, preview, Wi-Fi send). MIT. |
| `stl/plotter_face.stl`, `stl/pen_tube*.stl`, `stl/pen_spring.stl`, `stl/spring_cap.stl`, `stl/pen_wedge.stl` | The v5 parts, already in print orientation |
| `cad/plotter_face.py`, `cad/creality_toolhead_face.step` | v5 CAD script and Creality's face it builds on |
| `stl/clip.stl` | The older v4 clip (superseded) |
| `stl/v3/` | Slimmer sliders for people who printed the v3 (slider-in-guide) clip |
| `stl/bed_gauge.stl`, `stl/paper_clips/*.stl` | Optional paper clips that grip the bed edge, plus a gauge to pick the size |
| `cad/sparkx_i7_pen_plotter.py` | Parametric FreeCAD script that generates the three parts (STL + STEP) |
| `cad/paper_clip.py`, `cad/bed_gauge.py` | Scripts for the paper clips and gauge |
| `cad/*.step` | STEP files for editing in any CAD program |
| `examples/make_technical_drawing.py` | Makes the "engineering drawing" example (flange: views, section, dimensions, title block) as SVG + G-code |
| `examples/image_to_plot.py` | Any photo/painting → hatched pen drawing (flow-field hatching + contours), SVG + G-code + preview |
| `examples/make_homework.py` | Hand-lettered engineering homework page (own single-stroke font with Greek, fractions, powers; sketches) |
| `examples/plotgcode.py` | Shared writer for the two above: stroke ordering, speed presets `fine`/`normal`/`fast` (default normal: travel 300, draw 90, detail 40 mm/s, accel 3000), slows down on curves and small strokes |
| `docs/` | Renders |
| `LICENSE.md` | OCL v1.1 for the parts, MIT for the software |

## How the hardware works

- **v5 plotter face:** Creality's own toolhead face (from their open SPARKX_I7 CAD, re-exported as `cad/creality_toolhead_face.step`) with a square sleeve fused to its front, from the face's bottom edge (Z 19.6 in the face file's frame) up to Z 64, below the window. It clips on and pulls off exactly like the original.
- **Pen tube:** a square tube with two ears (left/right) that rest on the sleeve top. It slides in the sleeve: 0.55 mm clearance per side, with ribs in the bore leaving 0.15 mm (snug variant 0.10, loose 0.22).
- **Springs:** two flat zigzag springs (printed lying down, so they bend within the layers) stand on the ears. A `spring_cap` plate slides into grooves in two towers beside the sleeve and squeezes them 1 mm. They push the tube **straight down** (about 0.63 N/mm together: ~65 g at rest, ~105 g at 0.6 mm press), never sideways, so they always beat the friction. That was v3's failure: its springs pushed the slider sideways, which made the friction that held it up. Beam strain stays under 2 % up to 6 mm of lift. Pens go in and out through the cap; the tube and springs stay in.
- **Pen hole:** inside the tube, a 120° V-groove at the back, so any pen from 7 to 12.6 mm sits centred. The **wedge**, pushed down in front of the pen, clamps it. Pull it up by its tab to release.
- **Pen axis:** X 105.5 (face centre), 11.35 mm in front of the face's front surface.
- **History:** v2 clip wobbled; v3 slider stuck (side springs caused friction); v4 flexure was rejected by the user as too fiddly. v5 copies the idea of plotter modules that replace a printer's removable front cover (concept only, no geometry).
- **Pen offset:** the pen sits in front of the nozzle. The default offset is X +6.35 mm, Y −88.0 mm (pen minus nozzle), from the v4 clip. For v5 it hasn't been measured and may be off by several mm. Users correct it once with the calibration pattern. The exact Y value also shifts slightly with pen thickness, because thicker pens sit further forward in the V.
- **Reachable area for the pen:** about 254 × 172 mm (bed 260 × 260). The pen can't reach the back ~88 mm of the bed. The tool shows the reachable area in green.

## How a plot runs (G-code structure from the tool)

1. Comments, `G21`, `G90`, then `M104 S0` and `M140 S0` (heaters off).
2. `SET_VELOCITY_LIMIT ACCEL=3000 SQUARE_CORNER_VELOCITY=5`: gentler moves for steadier lines.
3. `G28`: home (pen pulled up, empty bed).
4. Move to the first point at pen-touch height (default Z 10), then `M117` message and `G4` countdown of 45 s. In that time the user tapes the paper, loosens the wedge so the pen rests on the paper, and pushes the wedge in.
5. Strokes: travel at pen-up Z (touch + lift), `G1 Z` down to touch − press, `G1` draw moves, then up again. Strokes that start where the last one ended keep the pen down.
6. Colour layers pause with a countdown so the user can swap pens.
7. End: Z to 40, bed forward, `SET_VELOCITY_LIMIT ACCEL=10000 SQUARE_CORNER_VELOCITY=12` (the i7's normal limits), then a 15 s countdown to pop the clip off.
8. After the file ends, the i7's screen app beeps and sends `M84` (motors off). That's why the printer is not homed after a plot, and why every file homes at the start.

Speed presets (`PRESETS` in the tool): Fast (default) press 0.6 / lift 0.6 mm, draw 120, travel 300 mm/s, accel 5000; Normal 0.8 / 1.0, 80, 250, 3000; Fine 1.0 / 1.5, 40, 150, 1500. Touch Z 10 mm, Z speed 20 mm/s. Strokes with gaps under `joinGap` (0.4 mm) are drawn as one. Pen lifts dominate plot time because of the i7's `max_z_accel: 100` (about 0.2 s per lift or drop).

## Printer facts (SparkX i7, stock firmware)

- It runs **Klipper** with **Moonraker** on port **7125** and **Fluidd** on port **4408**. The printer's IP is on its screen under Settings → Network.
- G-code files live in Moonraker's `gcodes` root.
- Limits from the stock `printer.cfg`: max_velocity 500, max_accel 10000, **max_z_velocity 20, max_z_accel 100**. The slow Z axis means pen lifts take most of a detailed plot's time (about 0.3 s per lift). Fewer, longer strokes plot faster.
- Starting a file from the screen app runs the full Creality preparation (see Safety rule 1). Starting through Moonraker (`/printer/print/start`, or upload with `print=true`) runs the file exactly as written. The screen app only sends a harmless fan/flag macro (`PRINT_PREPARING`) at the start, and `M84` at the end.
- `idle_timeout` is effectively disabled, but the end-of-job `M84` still unhomes the printer.
- Creality Print's G-code viewer rejects plotter files ("does not contain valid G-code") because they never extrude. That's expected and harmless.

### Moonraker API (for assistants with network access, after user consent)

```text
GET  http://<ip>:7125/printer/objects/query?print_stats&toolhead=homed_axes,position&extruder=target&display_status=message
POST http://<ip>:7125/server/files/upload    (multipart: file=@x.gcode, root=gcodes, optional print=true)
POST http://<ip>:7125/printer/print/start?filename=x.gcode
POST http://<ip>:7125/printer/print/cancel   (runs END_PRINT: clip must be off first)
GET  http://<ip>:7125/server/files/logs/klippy.log
```

`print_stats.state` is one of `standby`, `printing`, `paused`, `complete`, `cancelled`, `error`. `display_status.message` shows the current `M117` text, which is useful for following the countdowns.

## Helping a user set up (checklist)

1. **Print the parts:** `stl/plotter_face.stl` (tree supports, build plate only), `stl/pen_tube.stl`, 2× `stl/pen_spring.stl` (PETG), `stl/spring_cap.stl` and `stl/pen_wedge.stl`, as exported. 0.2 mm layers, 3 walls, 15–20 % infill. About 45 g. If the tube sticks or rattles in the sleeve, print `pen_tube_loose` / `pen_tube_snug`.
2. **Assemble:** pen into the carrier, then the wedge into the slot in front of the pen. Hold the carrier while pushing the wedge.
3. **Test the flexure:** push the carrier up ~1 mm with a finger. It should spring straight back, with no rattle sideways, and stop firmly after ~3 mm.
4. **Open the tool:** double-click `software/i7-plotter.html`. Enter the printer IP once (it's remembered in the browser).
5. **First plot:** click **Example: engineering drawing** or **Calibration pattern**. Clip off, bed empty, then **▶ Plot it**. Talk them through the 45 s countdown.
6. **Calibrate the offset:** plot the calibration pattern, measure the centre cross from the bed's front-left corner, compare with the preview, and add the difference to *Machine settings → Pen offset*.

## Troubleshooting

| Symptom | Likely cause → fix |
| --- | --- |
| Printer cleans the nozzle, heats, purges, keeps touching the bed | The file was started from the touchscreen or Creality Print → cancel (clip off first), then start it with **▶ Plot it** or Fluidd |
| "Must home axis first" / nothing moves | The printer isn't homed and *Home at start* is off → turn it back on (default), or home in Fluidd with the clip off and bed empty |
| **▶ Plot it** says it can't reach the printer | Wrong IP, different Wi-Fi network, or port not 7125 → check the IP on the printer screen; or download the G-code and upload it in Fluidd |
| "Sent, but the printer didn't confirm" | The browser blocked reading the reply (CORS). The file was usually still sent → check Fluidd's file list |
| Pen drags a line between strokes | Lift too small for the paper (cockled or taped edges) → raise *Pen up: lift* to 1–1.5 mm |
| Lines don't appear | Pen not touching → during the countdown, pull the wedge and let the pen rest on the paper; or lower *Pen-touch height* by 0.5 mm |
| Pen skips at the far left/right/back only | Bed or paper not flat, or tape bumps → flatten the paper; raise *press* to 1.5 mm |
| Wobbly lines | Tape across the face-to-toolhead seam on both sides (painter's or electrical tape) so the face can't rock. Check the pen is clamped tight by the wedge; print `pen_tube_snug` / `pen_tube_tight`; switch *Speed* to Normal or Fine |
| Pen goes up but not back down | v3 clip (slider sticks) → print v4, or `stl/v3/pen_slider.stl` / `pen_slider_loose.stl`, or sand the slider and rub graphite on it. v4: check nothing (stringing, elephant's foot) joins the carrier to the clip besides the two leaves |
| Pen presses too hard / too lightly (v4) | Lower or raise *press*; or change `LEAF_T` / `LEAF_W` and reprint |
| A flexure leaf cracked | It was bent past the stops or printed in brittle PLA → reprint in PETG; hold the carrier when fitting the wedge |
| Clip too tight or loose | Adjust `CLR` (gap) or `RIB_H` (rib height) in the CAD script and reprint the clip |
| Drawing is shifted | Pen offset needs calibrating (see above) |
| Text missing from an SVG | Text must be converted to paths (Inkscape: *Path → Object to Path*). `<text>`, `<image>` and `<use>` are skipped |
| Filled shapes plot as outlines only | Expected: the plotter follows outlines. Use hatching/fill extensions in Inkscape for filled areas |

## Making drawings

- Any SVG works: line art, coloring pages, logos (converted to paths), technical drawings. The tool supports paths, all shapes, transforms and curves.
- **Stroke colours become pen layers**, with a pause between colours.
- For bitmaps: trace with Inkscape *Path → Trace Bitmap* or picsvg.com. Use simple line art, not photos.
- **Handwriting and cursive:** best with single-line fonts, which draw one stroke per line instead of an outline. In Inkscape use *Extensions → Text → Hershey Text* (its script faces give cursive). Normal fonts plot as double outlines.
- **Arabic and other right-to-left or connected scripts:** type the text in Inkscape with a font that supports the script, so letters join correctly. Then convert it to paths with *Path → Object to Path*. The result is an outline font (hollow letters). For solid-looking letters, add a hatch fill with a plotter extension (for example the free AxiDraw/EggBot *Hatch Fill* extension for Inkscape), or use a single-line Arabic font if available.
- For drawings made in code, write polylines in millimetres to an SVG with `width="…mm" height="…mm"` and a matching `viewBox`, then use **Actual size** in the tool. `examples/make_technical_drawing.py` is a full example, including a tiny single-stroke font.

## Changing the parts (CAD)

Requirements: FreeCAD 1.x. Run `freecadcmd cad/sparkx_i7_pen_plotter.py` (on Windows set `PYTHONIOENCODING=utf-8`). It writes `stl/*.stl` and `cad/*.step`. Coordinates are in Creality's toolhead frame (from their open SPARKX_I7 CAD): X = left/right, Y = depth (front face of the fan cover at Y = 6.1; more negative is further toward the front of the printer), Z = up.

| Parameter | Default | Effect |
| --- | --- | --- |
| `CLR` | 0.15 | Gap between the clip arms and the fan cover, per side |
| `RIB_H`, `PAD_H` | 0.25, 0.3 | Crush ribs (arms) and pads (plate) for a tight fit |
| `ARM_T`, `HOOK` | 2.6, 1.6 | Arm thickness, how far the hooks reach behind the cover |
| `LEAF_T`, `LEAF_W`, `LEAF_L` | 0.6, 6, 22 | Flexure leaf thickness (keep a multiple of the layer height), width, free length. Pen force ∝ W·T³/L³ |
| `CZ0`, `CZ1` | −76, −38 | Carrier bottom/top (bottom leaf prints on the bed, top leaf is a bridge) |
| `TRAVEL` | 3 | Stop distance up and down |
| `PEN_BACK` | 9.2 | Pen axis distance in front of the clip plate (moving it changes the pen offset) |
| `V_APEX`, `POCKET_W` | 6.8, 13 | Pen V-groove position and cavity width |
| `WEDGE_L/T0/T1` | 34, 0.8, 7.4 | Wedge length and thickness range (sets the supported pen sizes) |

Keep the leaf strain low (3·T·travel/L² under ~1.5 % for PLA) so the leaves don't fatigue. When moving the pen axis, update the default pen offset in the tool.

## Changing the software

`software/i7-plotter.html` is plain HTML + JavaScript with no build step and no dependencies.

- `DEFAULTS`: all settings. They are saved in `localStorage` under `i7plotter.settings.v5`. Bump the version, and migrate in `loadStored()`, when defaults must change for existing users.
- `loadSVGText` → `flattenPath` / `shapeToPathData` → `toBed` → `simplify` (RDP) → `orderPaths` (nearest neighbour with reversal) → `plan()` → `buildGcode()`.
- `gcodeHeader`, `waitBlock(msg, secs)`, `setupGcode`, `calibrationDrawing`, `demoSVG`, and `FLANGE_SVG` (the example drawing).
- `sendToPrinter`: Moonraker upload with `print=true`, with a `no-cors` retry.
- `window.i7` exposes the internals for automated tests, for example `i7.buildGcode(i7.plan(), "name")`.
- Keep the output free of heating, extrusion, `START_PRINT` and `END_PRINT`.

## Project status and open questions

- v2 plotted real drawings but wobbled. v3's slider stuck up. v4 (flexure) was rejected. **v5 (plotter face) is printed and works**: the face fits like the original and has plotted paintings, handwriting and drawings. A strip of tape across the face-to-toolhead seam makes it steadier.
- Open: which tube fit works best for most printers; whether the springs take a set over time; measuring the v5 pen offset (default still from v4).

## Licenses

- Parts and CAD (`stl/`, `cad/`): **OCL v1.1**, because they were designed against Creality's open SPARKX_I7 CAD. Remixes must stay OCL v1.1 and non-commercial.
- Software (`software/`, `examples/`): **MIT**.
