---
title: Dates and time series
module: 5
position: 1
minutes: 35
objectives:
  - Parse dates and times
  - Resample and roll windows
  - Handle time zones
skills: [exploratory-data-analysis]
sources:
  - title: "pandas: Time series / date functionality"
    url: https://pandas.pydata.org/docs/user_guide/timeseries.html
  - title: "pandas: Windowing operations"
    url: https://pandas.pydata.org/docs/user_guide/window.html
  - title: "IANA Time Zone Database"
    url: https://www.iana.org/time-zones
---

## Why this matters

Sales per week, daily active users, sensor readings every minute, response times per hour: much real data is ordered in time. pandas has strong time-series tools, and the classic mistakes (dates stored as text, ignoring time zones, comparing a short month with a long one) are easy to avoid once you know them.

## Datetime basics

```python
import pandas as pd

events = pd.DataFrame({"ts": ["2026-12-21 08:15", "2026-12-21 23:50", "2026-12-22 00:10", "2026-12-23 12:00"]})
events["ts"] = pd.to_datetime(events["ts"], format="%Y-%m-%d %H:%M")
events = events.assign(
    date=events["ts"].dt.date, weekday=events["ts"].dt.day_name(), hour=events["ts"].dt.hour,
    week=events["ts"].dt.isocalendar().week, month=events["ts"].dt.to_period("M"),
    age_days=(pd.Timestamp("2026-12-24") - events["ts"]).dt.days,
)
print(events.to_string(index=False), "\n")

# Time zones: store in UTC, convert for display
utc = pd.Series(pd.to_datetime(["2026-12-21 21:30", "2026-12-22 05:00"])).dt.tz_localize("UTC")
print(pd.DataFrame({"utc": utc, "moscow": utc.dt.tz_convert("Europe/Moscow"), "novosibirsk": utc.dt.tz_convert("Asia/Novosibirsk")}).to_string(index=False))
print("same calendar day in UTC and Novosibirsk?", (utc.dt.date == utc.dt.tz_convert("Asia/Novosibirsk").dt.date).tolist())
```

```text
                 ts       date   weekday  hour  week   month  age_days
2026-12-21 08:15:00 2026-12-21    Monday     8    52 2026-12         2
2026-12-21 23:50:00 2026-12-21    Monday    23    52 2026-12         2
2026-12-22 00:10:00 2026-12-22   Tuesday     0    52 2026-12         1
2026-12-23 12:00:00 2026-12-23 Wednesday    12    52 2026-12         0 

                      utc                    moscow               novosibirsk
2026-12-21 21:30:00+00:00 2026-12-22 00:30:00+03:00 2026-12-22 04:30:00+07:00
2026-12-22 05:00:00+00:00 2026-12-22 08:00:00+03:00 2026-12-22 12:00:00+07:00
same calendar day in UTC and Novosibirsk? [False, True]
```

Time zones change which **day** an event belongs to: an order at 21:30 UTC on 21 December is already 22 December in Moscow and Novosibirsk. Store timestamps in UTC (or with explicit offsets), convert to the business's zone before grouping by day.

## Resampling

With a datetime index, `resample` groups by calendar periods, like a time-aware `groupby`:

```python
import numpy as np
import pandas as pd
pd.set_option("display.width", 120, "display.max_columns", 20)

rng = np.random.default_rng(5)
days = pd.date_range("2026-09-01", "2026-12-20", freq="D")
trend = np.linspace(100, 160, len(days))
weekly = np.where(days.dayofweek >= 5, 1.35, 1.0)                      # weekends are busier
orders = pd.Series((trend * weekly * rng.normal(1, 0.08, len(days))).round(), index=days, name="orders")

print("weekly totals (weeks ending Sunday):\n", orders.resample("W-SUN").sum().tail(4).to_string(), "\n")
monthly = orders.resample("MS").agg(["sum", "mean", "count"])
print("monthly (note: December is partial):\n", monthly.round(1), "\n")
print("average orders per day of week:", orders.groupby(orders.index.day_name()).mean().round(0).reindex(
      ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]).to_dict())

smooth = orders.rolling(7).mean()                                       # 7-day moving average removes the weekly pattern
print("\nlast 5 days, raw vs 7-day average:\n", pd.DataFrame({"raw": orders, "avg7": smooth.round(1)}).tail(5))
print("\nweek-over-week change of the 7-day average:", f"{smooth.iloc[-1] / smooth.iloc[-8] - 1:.1%}")
```

```text
weekly totals (weeks ending Sunday):
 2026-11-29    1088.0
2026-12-06    1125.0
2026-12-13    1164.0
2026-12-20    1243.0
Freq: W-SUN 

monthly (note: December is partial):
                sum   mean  count
2026-09-01  3474.0  115.8     30
2026-10-01  4191.0  135.2     31
2026-11-01  4598.0  153.3     30
2026-12-01  3384.0  169.2     20 

average orders per day of week: {'Monday': 127.0, 'Tuesday': 127.0, 'Wednesday': 130.0, 'Thursday': 125.0, 'Friday': 130.0, 'Saturday': 176.0, 'Sunday': 172.0}

last 5 days, raw vs 7-day average:
               raw   avg7
2026-12-16  164.0  173.6
2026-12-17  138.0  172.4
2026-12-18  181.0  177.0
2026-12-19  221.0  178.1
2026-12-20  200.0  177.6

week-over-week change of the 7-day average: 6.8%
```

- Frequency aliases: `D` (day), `W-SUN`/`W-MON` (weeks), `MS`/`ME` (month start/end), `QS`, `YS`, `h` (hour), `15min`.
- **Compare like with like**: December above is partial (20 days), so compare **daily averages**, not totals, or compare the same period last year.
- `rolling(7)` smooths noise and weekly cycles; `shift(7)` and `pct_change(7)` compare with a week earlier; `expanding()` gives running totals.
- Missing days: `asfreq("D")` exposes gaps; decide whether they mean zero (`fillna(0)`) or unknown.

## Common mistakes

- **Dates as strings**, so sorting and arithmetic misbehave.
- **Mixing time zones** or grouping UTC timestamps by local day.
- **Comparing partial periods** with full ones.
- **Ignoring weekly or seasonal patterns** when judging growth.
- **Gaps in time series** silently treated as present.

## Try it

You have hourly website visits with UTC timestamps. How do you get visits per local day in Moscow and the 28-day trend?

Possible answer: `s = df.set_index(pd.to_datetime(df["ts"], utc=True).dt.tz_convert("Europe/Moscow"))["visits"]`, then `daily = s.resample("D").sum()` (days in Moscow time) and `trend = daily.rolling(28).mean()`; compare the latest value with `trend.shift(28)` or the same period last year to account for seasonality.

## Summary

- Parse dates into datetime dtypes and use `.dt` for parts, durations and periods.
- Store in UTC and convert to the business time zone before grouping by day.
- `resample`, `rolling`, `shift` and `pct_change` summarise and compare over time; watch partial periods, seasonality and gaps.

## Key terms

- **Timestamp / datetime64:** A point in time.
- **Time zone conversion:** Showing the same instant in another zone.
- **Resample:** Grouping a time series by calendar frequency.
- **Rolling window:** A moving calculation over the last N periods.
- **Seasonality:** Regular patterns by weekday, month or season.
