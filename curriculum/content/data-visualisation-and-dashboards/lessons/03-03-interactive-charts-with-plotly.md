---
title: Interactive charts with Plotly
module: 3
position: 3
minutes: 25
objectives:
  - Build interactive charts with Plotly Express
  - Add hover information, filters and animation
  - Export charts for the web
skills: [charting-with-python]
sources:
  - title: "Plotly Express in Python"
    url: https://plotly.com/python/plotly-express/
  - title: "Plotly: Interactive HTML export"
    url: https://plotly.com/python/interactive-html-export/
  - title: "Vega-Lite / Altair documentation"
    url: https://altair-viz.github.io/
---

## Why this matters

Static charts suit reports and slides; interactive charts let readers explore: hover for exact values, zoom into a period, filter a category. Plotly produces interactive charts from pandas data in a line of Python and exports them as standalone HTML or into dashboards (lesson 5.3).

## Plotly Express

Install with `pip install plotly`. Plotly Express functions take a DataFrame and column names, like seaborn:

```text
import pandas as pd
import plotly.express as px

df = pd.read_csv("sales_by_month.csv", parse_dates=["month"])      # columns: month, region, revenue, orders

fig = px.line(
    df, x="month", y="revenue", color="region",
    title="Revenue by region: South overtook Centre in September",
    labels={"revenue": "Revenue (₽)", "month": ""},
    hover_data={"orders": True, "revenue": ":,.0f"},
    template="simple_white",
)
fig.update_traces(line_width=2.5)
fig.update_layout(hovermode="x unified", legend_title_text="")
fig.write_html("revenue.html", include_plotlyjs="cdn")     # standalone page
fig.write_image("revenue.png", scale=2)                     # static export (needs the kaleido package)
```

(Not run here: the package isn't installed in the course environment. The code follows the Plotly Express documentation.)

Other functions: `px.bar`, `px.scatter` (with `size`, `trendline="ols"`), `px.histogram`, `px.box`, `px.treemap`, `px.sunburst`, `px.choropleth` / `px.scatter_map` (lesson 4.3), and `facet_col` / `facet_row` for small multiples.

## Interaction that helps

- **Hover tooltips** with formatted, relevant fields (`hover_data`, `hover_name`); don't hide essential information only in tooltips.
- **Zoom and range sliders** for long time series (`fig.update_xaxes(rangeslider_visible=True)`).
- **Legend toggling** to show or hide series.
- **Dropdowns and buttons** (`updatemenus`) for simple filters; for richer filtering use a dashboard framework.
- **Animation** (`animation_frame="year"`) for change over time, with care: viewers struggle to compare frames, so give a static summary too.

## Alternatives

- **Altair** (Vega-Lite): declarative grammar of graphics, excellent defaults and linked selections.
- **Bokeh**: interactive plots and apps.
- **JavaScript libraries**: D3.js (full control), Observable Plot, ECharts, Chart.js, Highcharts (strong accessibility features).
- **No-code**: Datawrapper and Flourish for newsroom-quality interactive charts.

## Performance and accessibility

Large datasets (hundreds of thousands of points) slow the browser: aggregate first or use WebGL traces (`render_mode="webgl"` in `px.scatter`). Keep keyboard users and screen readers in mind: provide a title, a text summary and a data table or download alongside the interactive chart.

## Common mistakes

- **Interactivity for its own sake**: if one static message chart works, use it.
- **Essential information only on hover** (invisible on print and for many users).
- **Embedding huge raw datasets** in HTML.
- **Animations without a static summary.**

## Try it

Plan an interactive chart for monthly revenue of 12 product categories over 3 years. What interactions would you add and what would the static fallback be?

Possible answer: a line chart with the top 3 categories highlighted and the rest in grey, legend toggling, a unified hover showing all categories for a month, and a range slider; the static fallback is small multiples (one panel per category) with a message title, used in the PDF report.

## Summary

- Plotly Express builds interactive charts from DataFrames with hover, zoom, facets and animation.
- Add interaction that helps readers explore, not decoration; never hide essential information in tooltips.
- Export to HTML or images; aggregate large data; consider Altair, D3, Datawrapper and others.

## Key terms

- **Plotly Express:** High-level Plotly interface for DataFrames.
- **Tooltip:** Information shown on hover.
- **Range slider:** Control for zooming a time axis.
- **Animation frame:** Variable that steps an animated chart.
- **WebGL:** Browser technology for drawing many points quickly.
