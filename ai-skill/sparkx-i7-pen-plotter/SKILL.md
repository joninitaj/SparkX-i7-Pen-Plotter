---
name: sparkx-i7-pen-plotter
description: Helps set up and use the SparkX i7 Pen Plotter (a swap-on plotter face for the Creality SparkX i7 3D printer) - printing and assembling the parts, turning SVGs, photos, handwriting and drawings into safe plotter G-code, starting plots through Klipper/Moonraker, calibrating and troubleshooting. Use whenever someone mentions the SparkX i7 pen plotter, plotting with a SparkX i7, or making G-code for this plotter.
---

# SparkX i7 Pen Plotter

A swap-on **plotter face** for the Creality SparkX i7: the i7's own pull-off toolhead face with a spring-loaded pen tube on the front. The printer's Z axis lifts and lowers the pen. Project files: `README.md` (human guide) and `AGENTS.md` (full assistant guide: read it if it's available).

## Safety rules (always)

1. **Never start a plotter file from the printer's touchscreen or Creality Print.** The screen runs Creality's print preparation (bed probing, heating to 220 °C, purging, wiping), which ends in a loop on paper. Start plotter files through Klipper only: the browser tool's **Plot it** button, Fluidd (`http://<printer-ip>:4408`), or Moonraker's API.
2. **Pen pulled up into the tube (or out) and bed empty when a file starts.** Every file homes first (`G28`), and homing touches the bed. Paper goes down during the 45 s countdown after homing.
3. **To stop mid-plot:** pull the pen up first. Prefer Moonraker `POST /printer/emergency_stop` then `POST /printer/firmware_restart`; a normal cancel runs `END_PRINT` (cleaning station, heating).
4. Plotter G-code must never heat or extrude: no `M104`/`M109`/`M140`/`M190` above 0, no `START_PRINT`/`END_PRINT`, no `E` moves. Check every file before sending.
5. If you can control the printer yourself, **ask before every motion command or file start**, and confirm each time: pen pulled up, bed empty, the user is watching. Status queries are always fine.
6. Never start a normal 3D print with the plotter face fitted.
7. Never put the user's IP address or personal details into files meant for sharing.

## Hardware in one minute

- Print from `SparkX-i7-Pen-Plotter-v5.3mf` (from the Creality Cloud listing; open in Creality Print, i7 profile): plate 1 the face (tree supports, build plate only), plate 2 pen tube + 2 springs + spring cap + wedge, plate 3 optional tube fits (snug / tight / loose).
- Assemble: tube into the sleeve, a spring on each ear, slide the cap in, pen down through the cap into the V-groove (7-12.6 mm pens), wedge in front of the pen.
- Swap: pull the original face off, push the plotter face on until it clicks. **For extra stability, tape across the face-to-toolhead seam on both sides** (painter's or electrical tape).
- Wobble fixes, in order: tape the face; check the pen is clamped tight by the wedge; print `pen_tube_snug` or `pen_tube_tight`; use a slower speed preset.

## Making drawings

- **Any SVG:** `software/i7-plotter.html` (offline browser tool). Drop in the SVG, preview, Plot it. Text in SVGs must be converted to paths.
- **Photos and paintings:** `python examples/image_to_plot.py photo.jpg --width 200 --height 140 --preset normal` (needs numpy, opencv-python, scikit-image, pillow). Options: `--crop x0,y0,x1,y1` (fractions), `--detail`, `--contrast`, `--gamma`, `--edges`. Writes `.gcode`, `.svg` and `_preview.png`. Use the user's own or public-domain pictures.
- **Handwriting / homework:** `examples/make_homework.py` (single-stroke font with maths markup `_{}`, `^{}`, `\frac{}{}`, `\sqrt{}`).
- **Drawings in code:** write polylines in mm and pass them to `examples/plotgcode.py`:

```python
from plotgcode import write_all
write_all(paths, W, H, "name", outdir, title="my drawing", preset="normal")  # paths: list of [(x, y), ...] in mm
```

Presets: `fine` (draw 50 mm/s), `normal` (90, default), `fast` (160). It orders strokes, slows on curves and short strokes, homes, counts down 45 s, draws, and ends with the pen raised. Fast speeds look worse on detailed art: suggest normal or fine.

## Plot area and calibration

- Pen offset from nozzle: default X +6.35, Y -88.0 mm (`--offset`). Calibrate once with the tool's **Calibration pattern**.
- Reachable area about 254 x 172 mm; drawings of about 200 x 140 mm fit an A4 sheet landscape. Default origin (33, 16).

## Printer API (Moonraker, port 7125, after user consent)

```
GET  /printer/objects/query?print_stats&display_status=message&toolhead=homed_axes
POST /server/files/upload        multipart: file, root=gcodes, optional print=true
POST /printer/print/start?filename=NAME.gcode
POST /printer/emergency_stop  then  POST /printer/firmware_restart
```

`display_status.message` shows the countdown text. After a job the i7 sends `M84`, so every file homes at the start.

## Troubleshooting quick table

| Symptom | Fix |
| --- | --- |
| Printer heats / wipes / probes on paper | Started from the screen. Pull pen up, emergency stop, restart from Fluidd or the tool |
| No lines | Pen not touching: during the countdown release the wedge and let the pen rest on the paper |
| Pen drags between strokes | Raise lift (pen up) to 1-1.5 mm |
| Wobbly lines | Tape the face, tighter tube variant, slower preset |
| Drawing shifted | Calibrate the pen offset |
| Tube sticks / rattles | `pen_tube_loose` / `pen_tube_snug` or `pen_tube_tight` |
