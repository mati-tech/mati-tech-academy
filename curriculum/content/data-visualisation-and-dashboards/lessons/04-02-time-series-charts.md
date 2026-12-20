---
title: Time series charts
module: 4
position: 2
minutes: 30
objectives:
  - Plot trends, seasonality and rolling averages
  - Handle dates, gaps and time zones
  - Compare periods fairly
skills: [charting-with-python, data-visualisation-design]
sources:
  - title: "pandas: Time series / date functionality"
    url: https://pandas.pydata.org/docs/user_guide/timeseries.html
  - title: "Hyndman & Athanasopoulos: Forecasting: Principles and Practice (time series graphics)"
    url: https://otexts.com/fpp3/graphics.html
  - title: "Datawrapper Academy: Line charts"
    url: https://academy.datawrapper.de/
---

## Why this matters

"How is it changing?" is the most common business question, and time series charts answer it. But raw daily data is noisy, weeks and months have different lengths, seasonality creates fake "trends", and incomplete periods create fake drops. A few techniques make time charts trustworthy.

## The basics

- Time goes **left to right** on the x-axis, at even spacing.
- **Line charts** for continuous series; **columns** for few discrete periods (quarterly totals).
- Use clear date labels (Jan 2026, Q3) and avoid crowded ticks.
- Mark **events** (launches, price changes) and **incomplete periods**.

## Smoothing, resampling and comparing

```python
import numpy as np
import pandas as pd

rng = np.random.default_rng(3)
days = pd.date_range("2026-08-01", "2026-11-30", freq="D")
weekday_effect = np.where(days.dayofweek >= 5, -40, 10)        # fewer orders at weekends
trend = np.linspace(200, 260, len(days))
orders = pd.Series(trend + weekday_effect + rng.normal(0, 15, len(days)), index=days).round()

rolling = orders.rolling(7).mean()                              # 7-day average removes the weekly cycle
monthly = orders.resample("ME").sum()                           # totals per calendar month
per_day = orders.resample("ME").mean()                          # average per day (fair across month lengths)
print("monthly totals:\n", monthly.astype(int).to_string())
print("average per day:\n", per_day.round(1).to_string())
print(f"Nov vs Aug, total: {monthly.iloc[-1] / monthly.iloc[0] - 1:+.1%}; "
      f"per day: {per_day.iloc[-1] / per_day.iloc[0] - 1:+.1%}")
print(f"last 7-day average {rolling.iloc[-1]:.0f} vs first {rolling.dropna().iloc[0]:.0f}")
```

```text
monthly totals:
 2026-08-31    6252
2026-09-30    6528
2026-10-31    7172
2026-11-30    7441
Freq: ME
average per day:
 2026-08-31    201.7
2026-09-30    217.6
2026-10-31    231.4
2026-11-30    248.0
Freq: ME
Nov vs Aug, total: +19.0%; per day: +23.0%
last 7-day average 249 vs first 190
```

August has 31 days and November 30, so totals understate November's growth slightly; **per-day averages** compare fairly. The 7-day rolling average removes the weekend dip so the trend shows.

Other fair comparisons:

- **Year over year** (November 2026 vs November 2025) to remove seasonality.
- **Indexing** (set the first period = 100) to compare series with different scales.
- **Same-day-of-week** comparisons for weekly cycles.
- **Seasonal decomposition** (trend, seasonality, remainder) for analysis (statsmodels `seasonal_decompose`).

## Dates, gaps and time zones

- Parse dates properly (`pd.to_datetime`), store timestamps in **UTC**, convert to local time for display (an online shop's "day" should be Moscow time if customers are in Moscow).
- Missing days should be **gaps or zeros** depending on meaning: no data (gap) vs no sales (zero). `asfreq("D")` reveals missing dates.
- Don't connect points across long gaps without marking them.
- The **current incomplete period** should be excluded, labelled "so far", or projected.

## Showing many series

With many lines, highlight one or two and grey the rest, use small multiples, or show ranks with a bump chart. Start the y-axis at zero for totals when the size of change matters; for rates and indices a clearly labelled non-zero axis is fine (lesson 2.3).

## Common mistakes

- **Raw daily noise** without smoothing.
- **Comparing months by totals** when they have different lengths or working days.
- **Seasonal patterns read as trends** (December peak "growth").
- **Partial current month** shown as a collapse.

## Try it

Monthly sign-ups rose from 800 in June to 1,300 in December. The marketing team says the new campaign (September) worked. What would you chart to check?

Possible answer: a 24-month line chart to see last year's seasonality (maybe sign-ups always rise towards December), a year-over-year comparison by month, the campaign start marked, and per-day averages; if possible a comparison group (regions without the campaign). Only then judge the campaign.

## Summary

- Plot time left to right; smooth noise with rolling averages; resample to sensible periods.
- Compare fairly: per-day averages, year over year, indexing; separate seasonality from trend.
- Handle time zones, gaps and incomplete periods explicitly; highlight or facet many series.

## Key terms

- **Rolling average:** Mean over a moving window.
- **Resampling:** Changing a time series' frequency.
- **Seasonality:** Regular repeating patterns.
- **Year over year:** Comparing with the same period last year.
- **Index (=100):** Scaling series to a common starting point.
