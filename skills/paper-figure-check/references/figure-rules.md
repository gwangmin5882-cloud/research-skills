# Figure rules and the manual checklist

Use the checklist when no script can run. Values are typical; the lab profile and the target journal's author guide decide.

## Typical widths (check the author guide of the target; these are common values, not rules)
| Venue family | Single column | Double column |
|---|---|---|
| Nature-family | about 89 mm | about 183 mm |
| IEEE | about 88.9 mm (3.5 in) | about 181 mm (7.16 in) |
| Elsevier | about 90 mm | about 190 mm |
| ML conferences | about 85 mm (a column) | about 140 to 170 mm (text width) |

If a figure is drawn at one size and placed at another, every text size scales with it: a 9 pt label in a 170 mm figure shrinks to 4.5 pt in an 85 mm column. That is why the PDF check takes `--target-width-mm`.

## Text
- At the final width: 6 pt minimum, 7 pt for normal text, panel labels 8 pt bold.
- One sans-serif family throughout (Arial or Helvetica); the same size for the same kind of text in every panel.
- Real text, not text drawn into a raster image. Fonts embedded as TrueType (matplotlib: `pdf.fonttype = 42`).
- Axis label = quantity (unit): "Force (N)", "Accuracy (%)". Greek letters and units spelled as in the paper text.

## Layout
- Tick labels must not touch. Long category names: shorten, rotate 30 to 45 degrees, or wrap on two lines.
- Direct labels (text next to a line or bar) must not sit on top of each other or on the data: move one, shorten it, or use a legend.
- Keep 1 mm of white space between the text and the edge of the figure; `layout="constrained"` in matplotlib does this.
- Legends outside the data area or in an empty corner, never over data.
- Panels aligned on a grid; panel labels a, b, c in the same place.

## Data honesty
- Bars start at zero. A cut axis needs a visible break and a note.
- Say what error bars are (SD, SEM, 95% CI) and n in the caption.
- Show individual points when n is small.
- The same colour means the same thing in every figure of the paper.

## Colour
- Colour-blind safe palette (Okabe-Ito). Do not rely on red versus green.
- Grayscale test: the figure should still be readable in black and white (use line styles and markers too).

## Files
- Vector PDF or SVG for line art and plots. Raster (PNG, TIFF) at 300 dpi or more for photographs, 600 dpi or more for line art that must be raster.
- No title inside the figure; the caption carries it. No border around the whole figure.

## Manual checklist (when the scripts cannot run)
1. Open the figure at the final column width (or zoom so that it is the same apparent size). Can every label be read?
2. Does any text touch other text, the axes, or the edge? Zoom into the corners and the x-axis labels.
3. Is every axis labelled with its unit?
4. Does the figure still work in grayscale?
5. Do the numbers in the figure match the table and the text?
Say in the hand-over that the check was done by eye.
