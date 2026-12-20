---
title: Colour and accessibility
module: 2
position: 1
minutes: 30
objectives:
  - Use sequential, diverging and categorical palettes correctly
  - Design for colour-vision deficiencies and contrast
  - Make charts accessible to screen-reader users
skills: [data-visualisation-design]
sources:
  - title: "W3C: Understanding WCAG 2.2, Contrast (Minimum)"
    url: https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
  - title: "ColorBrewer 2.0"
    url: https://colorbrewer2.org/
  - title: "Matplotlib: Choosing colormaps"
    url: https://matplotlib.org/stable/users/explore/colormaps.html
---

## Why this matters

Colour is the most powerful and most misused tool in charts. Used well it groups, highlights and encodes values; used badly it confuses, misleads or becomes invisible to the roughly 1 in 12 men and 1 in 200 women with colour-vision deficiency. Accessible charts are better charts for everyone.

## Three kinds of palette

| Palette | Use for | Example |
| --- | --- | --- |
| **Sequential** (light → dark of one hue) | Ordered values from low to high | Population density, sales volume |
| **Diverging** (two hues meeting at a neutral middle) | Values above/below a meaningful midpoint | Profit vs loss, change vs last year, vs target |
| **Categorical** (distinct hues) | Unordered groups | Product lines, regions (keep to about 5–7) |

Rules:

- Don't use a rainbow palette for ordered data: it has no natural order and creates false boundaries. Use perceptually uniform maps such as viridis or cividis.
- Use **grey for context** and one accent colour for the focus.
- Keep **meaning consistent**: the same category gets the same colour across all charts and dashboards; red/green conventions (bad/good) need a backup cue.
- Use your organisation's palette, checked for accessibility.

## Colour-vision deficiency

The most common forms make red and green hard to distinguish. Design so colour is **never the only cue**:

- Use palettes that differ in **lightness** as well as hue (blue/orange is a safe pair).
- Add **direct labels**, patterns or shapes.
- Test with simulators (Coblis, browser developer tools' vision emulation, Color Oracle).

## Contrast

WCAG 2.2 asks for a contrast ratio of at least **4.5:1** for normal text and **3:1** for large text and for graphical elements needed to understand content (lines, bars against the background). You can compute it:

```python
def luminance(hex_colour):
    r, g, b = (int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5))
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (r, g, b)]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]

def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)

pairs = [("#777777", "#FFFFFF", "grey label on white"),
         ("#595959", "#FFFFFF", "darker grey label on white"),
         ("#FFD700", "#FFFFFF", "yellow line on white"),
         ("#1F77B4", "#FFFFFF", "blue bar on white")]
for fg, bg, what in pairs:
    ratio = contrast(fg, bg)
    verdict = "text OK" if ratio >= 4.5 else ("graphics OK" if ratio >= 3 else "too low")
    print(f"{ratio:5.2f}:1  {verdict:11}  {what}")
```

```text
 4.48:1  graphics OK  grey label on white
 7.00:1  text OK      darker grey label on white
 1.40:1  too low      yellow line on white
 4.82:1  text OK      blue bar on white
```

Light grey labels and yellow lines are common accessibility failures.

## Beyond colour: accessible charts

- **Alternative text**: a short description of what the chart shows and its message ("Line chart: delivery times fell from 4.1 to 2.9 days between March and June").
- **Data tables** or downloadable data alongside charts.
- **Readable text**: at least 12 px on screens, no rotated labels where avoidable.
- **Keyboard and screen-reader support** for interactive charts (many charting libraries and tools such as Highcharts and Datawrapper have accessibility features).
- **Don't rely on hover** alone to reveal key information (touch screens, keyboards).

## Common mistakes

- **Rainbow colour maps** for continuous values.
- **Red vs green** as the only difference.
- **Too many categorical colours.**
- **No alt text** on charts in reports and websites.

## Try it

A dashboard shows profit by region on a map with a red-to-green rainbow and a legend with 10 colours. Redesign the colour scheme.

Possible answer: profit has a meaningful midpoint (zero), so use a diverging palette (for example orange for loss, blue for profit, light grey near zero) with 5–7 steps, checked in a colour-vision simulator; add labels or a tooltip with values, an alt text describing the key finding, and a table of regions below the map.

## Summary

- Use sequential palettes for ordered values, diverging for values around a midpoint, categorical for groups; avoid rainbows.
- Never use colour as the only cue; check contrast (4.5:1 text, 3:1 graphics) and simulate colour-vision deficiency.
- Provide alt text, data tables and readable, keyboard-accessible charts.

## Key terms

- **Sequential palette:** Colours ordered from light to dark.
- **Diverging palette:** Two hues around a neutral midpoint.
- **Categorical palette:** Distinct colours for unordered groups.
- **Contrast ratio:** Brightness difference between colours (WCAG).
- **Colour-vision deficiency:** Reduced ability to distinguish some colours.
