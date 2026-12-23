---
title: Time-series data and dashboards
module: 4
position: 2
minutes: 35
objectives:
  - Model and store IoT time series
  - Resample, align and detect gaps
  - Design useful operational dashboards
skills: [edge-data-processing]
sources:
  - title: "TimescaleDB documentation: hypertables and continuous aggregates"
    url: https://docs.timescale.com/
  - title: "Grafana documentation: dashboards"
    url: https://grafana.com/docs/grafana/latest/dashboards/
  - title: "pandas: time series / date functionality"
    url: https://pandas.pydata.org/docs/user_guide/timeseries.html
---

## Why this matters

IoT data is overwhelmingly **time series**: timestamped measurements from many devices. Storing it efficiently, querying it quickly ("average temperature per greenhouse per hour last month") and showing it in dashboards that help people act are core skills. Raw data is also messy: devices go offline, clocks drift and readings arrive late.

## Modelling and storage

A common data model: `(time, device_id, metric, value)` or a wide table per device type `(time, device_id, temp, rh, co2, battery)`, plus **metadata** (site, model, location) in a separate table joined by device ID.

Storage options:

- **Time-series databases**: TimescaleDB (PostgreSQL extension), InfluxDB, ClickHouse, QuestDB, VictoriaMetrics, Prometheus (for metrics).
- **Features**: time-based partitioning, compression (often 90%+), **retention policies** (drop raw data after N days), **continuous aggregates / downsampling** (keep hourly averages for years).
- **Data lakes** (Parquet files in object storage) for long-term analytics and ML.

Typical retention: raw data for 30–90 days, 1-minute aggregates for a year, hourly aggregates indefinitely.

## Cleaning and resampling

Devices report irregularly; analysis needs regular intervals. pandas makes this straightforward:

```python
import numpy as np
import pandas as pd

rng = np.random.default_rng(3)
times = pd.date_range("2026-12-01 08:00", periods=180, freq="1min") + pd.to_timedelta(rng.integers(-20, 20, 180), unit="s")
df = pd.DataFrame({"time": times, "temp": 21 + np.cumsum(rng.normal(0, 0.05, 180))})
df = df.drop(index=range(70, 95))                          # device offline 09:10–09:35
df.loc[120, "temp"] = 85.0                                 # a glitch (impossible jump)
df = df.set_index("time").sort_index()

clean = df[df["temp"].between(-20, 60)]                    # physical plausibility filter
per5 = clean["temp"].resample("5min").agg(["mean", "min", "max", "count"])
gaps = per5[per5["count"] == 0]
print(per5.iloc[12:20].round(2))
print("\nempty 5-min windows (device offline):", ", ".join(gaps.index.strftime("%H:%M")))
print("readings removed as implausible:", len(df) - len(clean))
```

```text
                      mean    min    max  count
time                                           
2026-12-01 09:00:00  21.26  21.22  21.28      5
2026-12-01 09:05:00  21.21  21.16  21.29      5
2026-12-01 09:10:00    NaN    NaN    NaN      0
2026-12-01 09:15:00    NaN    NaN    NaN      0
2026-12-01 09:20:00    NaN    NaN    NaN      0
2026-12-01 09:25:00    NaN    NaN    NaN      0
2026-12-01 09:30:00  21.66  21.66  21.66      1
2026-12-01 09:35:00  21.66  21.64  21.69      4

empty 5-min windows (device offline): 09:10, 09:15, 09:20, 09:25
readings removed as implausible: 1
```

Points to notice: the glitch was removed by a plausibility rule (not by averaging it away), the outage shows up as empty windows with `count == 0` instead of invented values, and keeping `count` tells you how much data each window rests on (the 09:30 window rests on a single reading as the device came back). Fill gaps (interpolation, forward-fill) only when the use case allows it, and mark filled values.

## Time handling

- Store **UTC** with timezone-aware timestamps; convert to local time only for display.
- Use **measurement time** from the device, synchronised by NTP or the network (LoRaWAN, cellular), and record arrival time separately to detect delays.
- Expect **late and duplicate** messages (QoS 1, store-and-forward): use upserts keyed on `(device_id, time)`.

## Dashboards that help

- **Start with decisions**: who looks at this and what will they do? Operators need current status and alarms; managers need trends and KPIs; engineers need detail for troubleshooting.
- **Status first**: devices online/offline, active alarms, last-seen times.
- Show **context**: thresholds, normal ranges, and units on every chart.
- Use **aggregation that matches the time range** (raw for the last hour, hourly for a month).
- Show **data quality**: gaps, stale data and battery levels, so "flat line" isn't mistaken for "stable".
- Tools: Grafana, ThingsBoard dashboards, cloud dashboards, or custom apps; alerts should go to people's channels (messaging, on-call) with clear runbooks.

## Common mistakes

- **Local time with daylight-saving** confusion in storage.
- **Averaging glitches** into data instead of filtering them.
- **Interpolating over long outages** and presenting invented data.
- **Keeping all raw data forever** at high cost.
- **Dashboards with 40 charts** and no clear status or actions.

## Try it

Design storage and dashboards for 2,000 cold-chain sensors reporting every minute.

Possible answer: TimescaleDB hypertable `(time, device_id, temp, battery, rssi)` partitioned by time with compression after 7 days, raw retention 90 days, continuous aggregates per 15 minutes (min/mean/max/count) kept 2 years for compliance; metadata table for locations and customers. Dashboards: an operator view with map/list of sensors in alarm, offline sensors and last-seen times; per-shipment temperature charts with thresholds and excursion periods; a weekly quality report (excursions, data completeness, batteries to replace).

## Summary

- Model IoT data as timestamped measurements plus metadata; use time-series databases with partitioning, compression, retention and downsampling.
- Clean with plausibility rules, resample to regular intervals, keep counts, and show gaps honestly; store UTC with measurement time.
- Design dashboards around decisions: status first, thresholds and units, matching aggregation, and visible data quality.

## Key terms

- **Time series:** Data points indexed by time.
- **Retention policy:** Rules for how long data is kept.
- **Continuous aggregate / downsampling:** Precomputed lower-resolution summaries.
- **Resampling:** Converting irregular data to regular intervals.
- **Upsert:** Insert or update, preventing duplicates.
