---
title: Maps and geographic data
module: 4
position: 3
minutes: 25
objectives:
  - Choose between choropleths, symbol maps and other maps
  - Normalise geographic data
  - Avoid common map mistakes
skills: [charting-with-python, data-visualisation-design]
sources:
  - title: "Datawrapper Academy: What to consider when creating choropleth maps"
    url: https://academy.datawrapper.de/article/134-what-to-consider-when-creating-choropleth-maps
  - title: "Plotly: Choropleth maps in Python"
    url: https://plotly.com/python/choropleth-maps/
  - title: "GeoPandas documentation"
    url: https://geopandas.org/
---

## Why this matters

Maps are attractive, and that's their danger: people make maps when location doesn't matter, and maps of raw totals mostly show where people live. Used for the right question, with normalised data and a sensible design, a map reveals regional patterns no table can.

## Is a map the right chart?

Use a map when **geography explains the pattern** (delivery times by distance from the warehouse, sales by region for planning routes, service coverage). If the question is "which region is biggest?", a sorted bar chart is easier to read. Large regions with few people (Siberia, Canada) dominate maps visually.

## Map types

| Map | Encodes | Use for |
| --- | --- | --- |
| **Choropleth** (filled areas) | A **rate or ratio** per area by colour | Orders per 1,000 residents per region |
| **Proportional symbol** (circles) | A **count or total** by symbol area | Revenue per city |
| **Dot density** | Individual events | Customer locations (privacy permitting) |
| **Heatmap / hexbin** | Density of points | Where incidents cluster |
| **Flow map** | Movement between places | Deliveries from warehouses |
| **Tile grid map** | Equal-size tiles per region | Comparing regions fairly regardless of area |

## Normalise

Totals on a choropleth mostly reflect population. Divide by a relevant base:

```python
regions = {                       # region: (orders, population in thousands)
    "Moscow":       (52_000, 13_150),
    "Tatarstan":    (9_800, 4_000),
    "Novosibirsk":  (6_100, 2_800),
    "Kaliningrad":  (2_900, 1_030),
    "Yakutia":      (900, 1_000),
}
by_total = sorted(regions, key=lambda r: regions[r][0], reverse=True)
by_rate = sorted(regions, key=lambda r: regions[r][0] / regions[r][1], reverse=True)
print("by total orders:     ", by_total)
print("by orders per 1,000:", by_rate)
for r, (orders, pop) in regions.items():
    print(f"  {r:12} {orders:>6} orders, {orders / pop:5.2f} per 1,000 residents")
```

```text
by total orders:      ['Moscow', 'Tatarstan', 'Novosibirsk', 'Kaliningrad', 'Yakutia']
by orders per 1,000: ['Moscow', 'Kaliningrad', 'Tatarstan', 'Novosibirsk', 'Yakutia']
  Moscow        52000 orders,  3.95 per 1,000 residents
  Tatarstan      9800 orders,  2.45 per 1,000 residents
  Novosibirsk    6100 orders,  2.18 per 1,000 residents
  Kaliningrad    2900 orders,  2.82 per 1,000 residents
  Yakutia         900 orders,  0.90 per 1,000 residents
```

(Fictional order numbers with approximate populations.) The ranking changes: per resident, Moscow still leads, but Kaliningrad jumps to second, ahead of Tatarstan and Novosibirsk, despite far fewer orders. Choose the base that matches the question: residents, households, stores, or area.

## Design choices

- **Classes**: 5–7 colour steps with sensible breaks (quantiles, equal intervals or meaningful thresholds), and a clear legend with units.
- **Palette**: sequential for rates, diverging around a meaningful midpoint (average, target) (lesson 2.1).
- **Projection**: use an equal-area projection for comparisons across large areas; web maps (Web Mercator) exaggerate the north.
- **Small areas**: label or inset them; consider a tile grid.
- **Labels and context**: key city names, borders, a title stating the pattern.

## Tools

Plotly (`px.choropleth`, `px.scatter_map`) with GeoJSON boundaries; GeoPandas plus Matplotlib for static maps; QGIS for full GIS work; Datawrapper, Power BI and Tableau map visuals; Kepler.gl for large point data. Boundaries for Russian regions, countries and cities are available as open GeoJSON (for example from OpenStreetMap-based datasets and Natural Earth).

## Privacy

Exact home locations of customers or patients are personal data: aggregate to areas with enough people, and avoid revealing individuals in sparse regions.

## Common mistakes

- **Choropleths of raw totals.**
- **Maps when a bar chart answers the question better.**
- **Too many colour classes** or a rainbow palette.
- **Plotting individuals' exact locations.**

## Try it

You want to show where your delivery service is under-used. Which map and normalisation would you choose?

Possible answer: a choropleth of orders per 1,000 households (or per 1,000 residents) by district, with a diverging palette around the city average so under-used districts stand out, plus a sorted bar chart of the lowest districts for exact comparison.

## Summary

- Use maps when geography explains the pattern; otherwise use bars.
- Choropleths need rates; totals suit proportional symbols; consider tile grids for fair area comparison.
- Choose classes, palette and projection carefully, and protect privacy by aggregating locations.

## Key terms

- **Choropleth:** Map with areas coloured by value.
- **Normalisation:** Dividing by a base such as population.
- **Proportional symbol map:** Circles sized by value.
- **Projection:** Method of flattening the globe.
- **GeoJSON:** A format for geographic shapes.
