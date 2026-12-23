---
title: Visualisation for science
module: 6
position: 1
minutes: 35
objectives:
  - Make clear, honest scientific plots
  - Choose plot types and scales
  - Export publication-quality figures
skills: [reproducible-scientific-computing]
sources:
  - title: "Matplotlib documentation: quick start guide"
    url: https://matplotlib.org/stable/users/explain/quick_start.html
  - title: "Rougier, Droettboom and Bourne (2014): Ten simple rules for better figures, PLOS Comput Biol"
    url: https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1003833
  - title: "Crameri, Shephard and Heron (2020): The misuse of colour in science communication, Nature Communications"
    url: https://www.nature.com/articles/s41467-020-19160-7
---

## Why this matters

A figure is often the only part of a paper or report people really look at. A good one shows the result at a glance and lets readers judge its uncertainty; a bad one hides the result, exaggerates it, or misleads (truncated axes, rainbow colour maps that invent boundaries, missing error bars). Plotting is also your main debugging tool: many numerical bugs are obvious the moment you look at a plot.

## The Matplotlib model

Use the object-oriented interface: a **Figure** contains one or more **Axes**; you call methods on the Axes. Save to vector formats (PDF, SVG) for line art and high-resolution PNG for images:

```python
import matplotlib
matplotlib.use("Agg")                                   # no screen needed (scripts, servers)
import matplotlib.pyplot as plt
import numpy as np, os

rng = np.random.default_rng(5)
t = np.arange(0, 300, 10.0)
counts = rng.poisson(1200 * np.exp(-t / 65) + 40)
model_t = np.linspace(0, 300, 400)
model = 1195 * np.exp(-model_t / 66.8) + 34.6

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.0, 2.8), constrained_layout=True)   # sized for a two-column page
ax1.errorbar(t, counts, yerr=np.sqrt(counts), fmt="o", ms=3, capsize=2, label="measured (±1σ Poisson)")
ax1.plot(model_t, model, "-", lw=1.5, label="fit: τ = 66.8 ± 1.6 min")
ax1.set(xlabel="time (min)", ylabel="counts per 10 min", title="(a) linear scale")
ax1.legend(frameon=False, fontsize=8)
ax2.semilogy(t, counts, "o", ms=3)
ax2.semilogy(model_t, model, "-", lw=1.5)
ax2.axhline(34.6, ls="--", lw=1, color="grey"); ax2.text(200, 40, "background", fontsize=8, color="grey")
ax2.set(xlabel="time (min)", ylabel="counts (log scale)", title="(b) log scale shows the background")
os.makedirs("figures", exist_ok=True)
fig.savefig("figures/decay.pdf"); fig.savefig("figures/decay.png", dpi=300)
for f in ["figures/decay.pdf", "figures/decay.png"]:
    print(f"saved {f}: {os.path.getsize(f) / 1024:.0f} KB")
print("axes:", [ax.get_title() for ax in fig.axes])
```

```text
saved figures/decay.pdf: 18 KB
saved figures/decay.png: 144 KB
axes: ['(a) linear scale', '(b) log scale shows the background']
```

On a log scale a pure exponential decay is a straight line, so the bend at late times in panel (b) reveals the constant background, something the linear panel hides. Choosing scales is part of the analysis, not just presentation.

## Honest plots

- **Show uncertainty**: error bars, shaded confidence bands, or the raw points behind a summary; say what the bars mean (standard deviation, standard error, 95% CI).
- **Label everything**: axis quantities and **units**, panel letters, legends or direct labels.
- **Axes**: bar charts start at zero; line plots may zoom, but make it clear; use log scales for data spanning orders of magnitude or for exponential/power-law relations (and label them).
- **Show the data**: for small samples, plot individual points (strip plots) rather than only bars of means.
- **Colour**: use perceptually uniform colour maps (`viridis`, `cividis`, `magma`) for continuous data and diverging maps (`RdBu`, `coolwarm`) centred on a meaningful zero; avoid `jet`/rainbow, which creates false boundaries and fails for colour-blind readers (about 8% of men).
- **Don't** use 3D effects, dual y-axes that invite false correlation, or cherry-picked ranges.

## Choosing a plot

| Question | Plot |
|---|---|
| How does y change with x? | Line or scatter, with uncertainty bands |
| How is a quantity distributed? | Histogram, kernel density, box or violin plot, ECDF |
| How do groups compare? | Points with error bars, box plots, strip plots |
| How do two variables relate? | Scatter (with transparency or hexbin for many points) |
| A field over 2D space | Image/heat map (`imshow`, `pcolormesh`) with a colour bar, or contours |
| Frequency content | Spectrum on log axes, spectrogram |
| Residuals of a fit | Residuals vs x or vs fitted value, with a zero line |

## Making figures reproducible

Generate every figure from a script (or a notebook cell that runs from raw data), never by hand-editing the image. Keep a style file (`matplotlib.style.use("paper.mplstyle")`) for consistent fonts and sizes, save the data behind each figure, and size figures at their final print size so fonts stay legible (8–10 pt).

## Common mistakes

- **Missing units or unexplained error bars.**
- **Rainbow colour maps.**
- **Unreadable small fonts** after shrinking a large figure.
- **Over-plotting** thousands of points into a solid blob.
- **Hand-edited figures** that can't be regenerated.

## Try it

You need to show how a simulated temperature field on a 2D plate evolves at four times, for a report printed in greyscale. How would you design the figure?

Possible answer: a 2×2 grid of panels (`plt.subplots(2, 2, sharex=True, sharey=True)`), one per time, using the same colour scale (`vmin`/`vmax` fixed) and one shared colour bar labelled "temperature (°C)"; a perceptually uniform map that also works in greyscale (`viridis`, `cividis` or `gray`), possibly with contour lines labelled with values; panel titles with times and units; axes labelled in metres; equal aspect ratio; saved as PDF at the final width; generated by a script from saved simulation output.

## Summary

- Use Matplotlib's Figure/Axes interface, save vector or high-resolution formats at final size, and generate figures from scripts.
- Show uncertainty, label quantities and units, choose scales deliberately, show the data, and use perceptually uniform, colour-blind-friendly colour maps.
- Pick the plot type for the question: trends, distributions, comparisons, relationships, fields, spectra or residuals.

## Key terms

- **Figure / Axes:** Matplotlib's container / individual plot.
- **Vector format:** PDF or SVG figures that scale without pixelation.
- **Log scale:** An axis spacing values by orders of magnitude.
- **Perceptually uniform colour map:** Equal data steps look like equal colour steps.
- **Error bar:** A visual indication of uncertainty.
