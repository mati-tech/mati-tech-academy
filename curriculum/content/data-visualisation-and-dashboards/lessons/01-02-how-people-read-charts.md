---
title: How people read charts
module: 1
position: 2
minutes: 30
objectives:
  - Rank visual encodings by how accurately people read them
  - Use pre-attentive attributes to draw attention
  - Reduce cognitive load
skills: [data-visualisation-design]
sources:
  - title: "Cleveland & McGill (1984): Graphical Perception"
    url: https://www.jstor.org/stable/2288400
  - title: "Heer & Bostock (2010): Crowdsourcing Graphical Perception"
    url: https://idl.cs.washington.edu/papers/crowdsourcing-graphical-perception/
  - title: "Tamara Munzner: Visualization Analysis and Design"
    url: https://www.cs.ubc.ca/~tmm/vadbook/
---

## Why this matters

A chart is a translation: numbers become positions, lengths, colours and shapes, and the reader translates them back. Some translations are read accurately and instantly; others make people guess. Knowing how perception works explains why bar charts beat pie charts for comparisons and how to make the important point jump out.

## Visual encodings, ranked

Research going back to Cleveland and McGill (1984), repeated with large online experiments, ranks how accurately people compare quantities:

| Accuracy | Encoding | Example |
| --- | --- | --- |
| Most accurate | **Position on a common scale** | Dot plot, bar chart ends, line chart |
| | Position on non-aligned scales | Small multiples |
| | **Length** | Bars |
| | Direction / slope, angle | Slope charts, pie slices |
| | Area | Bubbles, treemaps |
| | Volume, curvature | 3-D shapes |
| Least accurate | **Colour saturation / hue** for quantities | Heatmaps, choropleth maps |

Practical rules:

- For precise comparisons, **use position and length** (bars, dots, lines).
- **Angles and areas** are read poorly; avoid pies with many slices and bubble sizes for important comparisons.
- **Colour** is good for categories and for highlighting, weaker for exact values.
- **3-D effects** distort length and area; avoid them.

## Pre-attentive attributes

Some differences are noticed before conscious attention, in a fraction of a second: **colour (hue or intensity)**, **size**, **position**, **orientation**, **shape**, **enclosure**, **motion**. Use one of them to make the key element pop: one bar in a strong colour, the others grey.

Only one attribute should do the highlighting at a time; if everything is colourful and bold, nothing stands out.

## Gestalt principles

The brain groups elements automatically:

- **Proximity**: things close together seem related (keep labels next to their data).
- **Similarity**: same colour or shape seems related (use the same colour for the same category in every chart).
- **Enclosure**: boxes or shaded areas group things (highlight a period).
- **Connection**: lines connect points into a series (line charts imply continuity, so don't connect unrelated categories).
- **Continuity and closure**: we follow smooth paths and complete shapes.

## Cognitive load

Every element costs attention: legends that need back-and-forth looking, rotated labels, too many colours, gridlines, unclear units. Reduce load by:

- **Direct labels** instead of legends.
- **Horizontal bars** for long category names (no rotated text).
- **Sorting** bars by value unless order has meaning (time, age groups).
- **Few categories**: group the rest as "Other".
- **Consistent scales and colours** across charts.

## Common mistakes

- **Pie charts for comparing many similar values.**
- **Rainbow colours** with no meaning.
- **Legends far from the data.**
- **3-D bars and pies.**

## Try it

A pie chart shows market share of 8 bicycle brands with shares between 9% and 16%. Explain why it's hard to read and redesign it.

Possible answer: angles and areas of similar sizes are hard to compare, and 8 colours need a legend. Use a horizontal bar chart sorted by share with direct value labels, all bars grey except the brand you're discussing.

## Summary

- People read position and length most accurately, then angle and area, and colour least for quantities.
- Use one pre-attentive attribute (usually colour) to highlight the key message.
- Gestalt principles and lower cognitive load (direct labels, sorting, few categories) make charts easier to read.

## Key terms

- **Visual encoding:** Mapping data to a visual property.
- **Pre-attentive attribute:** A visual property noticed almost instantly.
- **Gestalt principles:** Rules of how we group visual elements.
- **Cognitive load:** Mental effort needed to read a chart.
- **Direct labelling:** Placing labels next to the data.
