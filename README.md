# SparkX i7 Pen Plotter: swap-on plotter face

Turn a Creality SparkX i7 into a pen plotter. **No tools, no screws, and you don't open anything on the printer.** Pull off the i7's toolhead face (the cover with the SPARKX logo) and push on the **plotter face** instead: the same cover, with a pen holder on the front. A free browser tool turns any SVG into G-code that lifts and lowers the pen with the Z axis automatically.

> **Status: v5, prototype.** v2-v4 were clips over the front of the head (v2 wobbled, v3's slider stuck, v4's flexure was too fiddly). v5 replaces the whole face: the face itself is Creality's own part from their open SPARKX_I7 CAD, so it fits like the original. The pen sits in a square tube that slides in a sleeve on the front, and two printed springs push it **straight down** (never sideways, which is what made v3 stick). Printed and tested: the face clicks on like the original, and it has plotted photos-turned-drawings, handwriting and technical drawings.

> **Printable parts:** this repo holds the software, examples and AI skill. The printable parts (the ready-to-print 3MF project with all plates and settings, the STLs and the CAD) are on **Creality Cloud**: search for *SparkX i7 Pen Plotter*.

![v5 plotter face](docs/plotter_face_v5.png)

## Quick start (no AI or coding needed)

1. Print the parts below (easiest: download `SparkX-i7-Pen-Plotter-v5.3mf` from Creality Cloud and open it in Creality Print, it has every plate and setting ready) and put the pen in.
2. Open `software/i7-plotter.html` in any browser. It runs offline.
3. Once: type your printer's IP address in *4 · Send to printer* (printer screen → Settings → Network).
4. Pick a drawing: drop in an SVG, or click **Example: engineering drawing**.
5. **Pen pulled up into the tube (or out), bed empty**, then press **▶ Plot it**.
6. The printer homes, then waits 45 s over the paper area. In that time: tape the paper down, loosen the wedge so the pen drops onto the paper, and push the wedge back in.
7. It draws. When it beeps at the end, pull the pen up into the tube.

Using an AI assistant to help? Point it at [`AGENTS.md`](AGENTS.md): it explains the whole project, the printer quirks and the safety rules. For Claude, install the ready-made skill in [`ai-skill/`](ai-skill/).

Want to plot a **photo or painting**? See [Photos to drawings](#photos-to-drawings) below.

## Print 6 parts

All part files are in the Creality Cloud download.

| Part | Size | Print orientation | Notes |
| --- | --- | --- | --- |
| `plotter_face.stl` | 55 × 69 × 92 mm | As exported (standing, bottom down) | PETG best, PLA fine. **Supports: tree, build plate only** (for the roof and the latch tabs inside) |
| `pen_tube.stl` | 23 × 18 × 46 mm | As exported (ears down) | No supports. Also `pen_tube_snug` / `pen_tube_tight` / `pen_tube_loose` (see below) |
| `pen_spring.stl` | 18 × 12 × 2.6 mm | As exported (flat) | **Print 2.** PETG strongly preferred. No supports |
| `spring_cap.stl` | 25 × 24 × 2.4 mm | As exported | No supports |
| `pen_wedge.stl` | 40 × 10 × 10 mm | As exported | No supports |

0.2 mm layers, 3 walls, 15-20 % infill, about 45 g. **No hardware needed.** Clean any support and elephant's-foot from the sleeve's square hole.

**Picking the tube fit:** print `pen_tube.stl` first. Without springs, it should slide down through the sleeve under its own weight but not rattle. If it sticks, print `pen_tube_loose.stl`; if it rattles, print `pen_tube_snug.stl`, or `pen_tube_tight.stl` (0.05 mm per side) if it still wobbles. The springs push hard enough to overcome a little friction, so lean towards snug: snug means less wobble.

Older clips (v2-v4): `stl/clip.stl` (v4) and `stl/v3/` stay in the repo; `cad/sparkx_i7_pen_plotter.py` builds them.

## Paper clips (optional)

Low-profile clips that hold the paper by gripping the bed edge. Each is about 2 g and prints on its side with no supports.

1. Print `stl/bed_gauge.stl` (about 5 g). Slide its slots onto the left or right bed edge, with the PEI sheet on the bed. The tightest slot that still slides on is your size.
2. Print two of `stl/paper_clips/paper_clip_<size>mm.stl` in that size.
3. Slide one onto the left and one onto the right bed edge, over the paper. Keep drawings about 10 mm away from the clips.

## Assemble (1 minute)

1. Drop the **pen tube** into the square **sleeve** on the front of the plotter face. Its two ears rest on top of the sleeve.
2. Stand a **spring** on each ear, between the tube and the tall side wall.
3. Slide the **spring cap** into the grooves of the two side walls from the front, pressing the springs down a little, until it stops. Its pockets hold the spring tops.
4. Push a pen down through the cap into the tube. The back of the hole is a V-groove, so any pen from **7 to 12.6 mm** sits centred.
5. Push the **wedge** down in front of the pen until it's snug. To release the pen, pull the wedge up by its tab.

**How it moves:** when the pen touches the paper and the nozzle goes a little lower, the tube lifts and squeezes the springs. They push it **straight down**, about 65 g at rest, about 105 g at the Fast preset's 0.6 mm press (plus the pen's weight). Nothing pushes it sideways, so friction stays small and the springs always win: the pen comes back down by itself. Ribs in the sleeve keep the side play to about 0.15 mm.

To change pens, pull the wedge and lift the pen out through the cap. The tube and springs stay in.

## Swap the face

- **Off:** pull the original SPARKX face straight forward off the head, the same way you always remove it.
- **On:** push the plotter face straight on until it clicks, exactly like the original.
- **Extra steady (recommended for detailed drawings):** put a strip of tape (painter's tape or electrical tape) across the seam between the plotter face and the toolhead, on both sides. It stops the face rocking on its clips, so lines come out crisper. It peels off cleanly when you swap back.

The tube hangs in front of the head. The sleeve's and tube's bottoms are level with the face's bottom edge, so they're always above the nozzle tip. Only the pen sticks out below.

## How a plot runs

**Never start a plotter file from the printer's screen** (or by sending it from Creality Print). The screen app always runs its own preparation first: probing the bed, heating the nozzle to 220 °C, and purging and wiping filament. Start plotter files through Klipper instead, which runs the file exactly as written:

- **From the tool (easiest):** **▶ Plot it** uploads the file and starts it. Your computer must be on the same Wi-Fi as the printer.
- **Fluidd:** click **Open Fluidd** (or go to `http://<printer-ip>:4408`), upload the downloaded `.gcode` and press print there.

Every file:
1. switches the heaters off and never extrudes
2. lowers the acceleration for steadier lines
3. homes, with the pen pulled up and nothing on the bed
4. parks over the start of the drawing at pen-touch height and counts down 45 s, so you can tape the paper and drop the pen onto it
5. draws
6. lifts the head and brings the bed forward
7. counts down 15 s for you to pull the pen up

After a file ends, the printer beeps like after a normal print and switches its motors off. That's why every file homes at the start.

Creality Print's G-code viewer can't open plotter files ("does not contain valid G-code"), because they never extrude. That's expected; the preview in the tool is your check.

## Setting the pen

The pen only needs to **touch the paper**. If the nozzle goes lower, the tube just lifts against the springs, so this doesn't need to be precise. During the 45 s countdown at the start of every plot, the nozzle sits at pen-touch height. Pull the wedge up, let the pen drop onto the paper by its own weight, then push the wedge back in. If you leave the pen in the tube, it stays right for the next plot.

Need to stop mid-drawing? **Pull the pen up (or out) first, then cancel.** Cancelling makes the i7 lift the head, drive to its cleaning station and wipe the nozzle.

Convert text to paths before importing an SVG (Inkscape: *Path → Object to Path*). Coloring pages traced with picsvg.com or Inkscape's *Trace Bitmap* work well. Drawings with several stroke colours pause between them so you can swap pens.

## Photos to drawings

`examples/image_to_plot.py` turns any photo or painting into a hand-drawn-looking pen drawing: cross-hatching that follows the shapes, plus ink outlines. It writes an SVG, a G-code file ready to plot, and a preview PNG.

```
pip install numpy opencv-python scikit-image pillow
python examples/image_to_plot.py photo.jpg --width 200 --height 140 --preset normal
```

Useful options: `--crop x0,y0,x1,y1` (fractions, to zoom on a face), `--detail` (denser hatching), `--contrast`, `--preset fine|normal|fast`. Portraits and strong-light paintings work best. Use public-domain or your own pictures. (The Caesar examples are made from Lionel Royer's 1899 painting *Vercingetorix Throws Down his Arms at the Feet of Julius Caesar*, public domain.)

`examples/make_homework.py` (handwritten engineering homework in a single-stroke font) and `examples/make_samurai.py` (a vector scene with hidden lines) are more examples. All three share `examples/plotgcode.py`, which orders the strokes and slows down on curves and small details for clean lines.

## Calibrating the pen offset

The pen sits in front of the nozzle, so every coordinate is shifted by the **pen offset**. The default (X +6.35, Y −88.0 mm) is estimated from Creality's CAD, so check it once:

1. Click **Calibration pattern** and plot it. It draws a frame 5 mm inside the reachable area, five crosses and an arrow pointing to the back.
2. Measure the **centre cross** from the bed's front-left corner and compare it with the preview.
3. In *Machine settings*, add the difference (measured − expected) to the offset values.

Reachable area: about **254 × 172 mm** (A5 fits easily; an A4 sheet laid landscape covers a 200 × 140 mm drawing).

## Settings reference

| Setting | Default | Meaning |
| --- | --- | --- |
| Pen-touch height | 10 mm | Nozzle Z when the pen just touches the paper |
| Speed | Fast | Fast / Normal / Fine presets for the five settings below. Pick **Fine** if lines wobble. |
| Pen down: press | 0.6 mm (Fast) | How far below touch height the nozzle goes while drawing |
| Pen up: lift | 0.6 mm (Fast) | How far above touch height it goes between strokes. Raise it if the pen drags between strokes. |
| Draw / travel speed | 120 / 300 mm/s (Fast) | Slow down for pencils and textured paper |
| Acceleration | 5000 mm/s² (Fast) | Lower gives steadier lines, higher is faster. The i7's normal value (10000) is restored at the end. |
| Z speed | 20 mm/s | The i7's maximum |

**What limits speed:** the i7 only lets Z accelerate at 100 mm/s², so every pen lift and drop costs about 0.2 s, whatever the other settings are. On detailed drawings with hundreds of strokes, that's most of the time. Short lifts (the Fast preset) and joining strokes that touch both help. The engineering-drawing example takes about 4 min on Fast, down from 7.5 min.
| Countdown | 45 s | Time at the start to tape paper and set the pen |

## Safety

- **Never home with the pen sticking out below the tube, or paper on the bed.** (The plotter face and tube are safe: they end level with the face's bottom edge.) Homing wipes the nozzle and touches the bed, and the pen hangs below the nozzle.
- Never start a normal print with a pen fitted. Swap back to the original face for normal printing; the plotter face keeps the original's fan openings, but it's printed, not the factory part.
- The G-code has no heating and no extrusion.

## Remixing

The v5 parts (in the Creality Cloud download) are generated by `cad/plotter_face.py` (FreeCAD 1.x: `freecadcmd cad/plotter_face.py`) from Creality's face, `cad/creality_toolhead_face.step`. Change `RIB_H` if every tube is too loose or tight, `PRELOAD` / `SPR_T` / `SPR_N` for lighter or firmer pen pressure, or `SLEEVE_TOP` for a longer guide. The older clips come from `cad/sparkx_i7_pen_plotter.py`: Change `CLR` or `RIB_H` if the clip is too tight or loose, `HOOK` for a stronger or lighter snap, or `LEAF_T` / `LEAF_W` / `LEAF_L` for a softer or firmer pen (pressure scales with width × thickness³ / length³), then re-run it. `examples/make_technical_drawing.py` makes the engineering-drawing example. STEP files are in `cad/`.

## Licenses

- **Mechanical parts and CAD:** Open Community License (OCL v1.1). Designed against Creality's open SparkX i7 CAD (github.com/CrealityOfficial/SPARKX_I7, OCL v1.1); share remixes under the same license, non-commercially.
- **Software:** MIT.
- Original design. The face body is Creality's own part (`cad/creality_toolhead_face.step`, from their OCL v1.1 CAD); the pen holder is new. It contains no geometry from other plotter projects.
