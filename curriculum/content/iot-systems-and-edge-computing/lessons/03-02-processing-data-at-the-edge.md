---
title: Processing data at the edge
module: 3
position: 2
minutes: 35
objectives:
  - Filter, aggregate and compress data
  - Detect anomalies locally
  - Reduce bandwidth and cost
skills: [edge-data-processing]
sources:
  - title: "Wikipedia: Exponential smoothing"
    url: https://en.wikipedia.org/wiki/Exponential_smoothing
  - title: "Wikipedia: Deadband"
    url: https://en.wikipedia.org/wiki/Deadband
  - title: "NIST/SEMATECH e-Handbook: EWMA control charts"
    url: https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc324.htm
---

## Why this matters

Sending every raw reading to the cloud is expensive (cellular data, LoRaWAN airtime, storage), slow and usually pointless: most readings say "nothing changed". Edge processing sends **less but better** data: changes, aggregates and events, while catching problems immediately where they happen.

## Reduction techniques

```python
import numpy as np

rng = np.random.default_rng(12)
minutes = 24 * 60
temp = 4.0 + 0.4 * np.sin(np.linspace(0, 6 * np.pi, minutes)) + rng.normal(0, 0.05, minutes)   # a fridge, 1 reading/min
temp[900:960] += np.linspace(0, 5, 60)                                                           # door left open at 15:00
temp[960:1000] = temp[959] - np.linspace(0, 5, 40)

# 1. Deadband (report on change): send only when the value moved more than 0.3 °C since the last sent value
sent, last = [], None
for i, v in enumerate(temp):
    if last is None or abs(v - last) >= 0.3:
        sent.append(i); last = v
# 2. Aggregation: one message per 15 minutes with min/mean/max
agg = temp[: minutes // 15 * 15].reshape(-1, 15)
summary = np.column_stack([agg.min(1), agg.mean(1), agg.max(1)])

print(f"raw: {minutes} messages | deadband 0.3 °C: {len(sent)} messages ({len(sent) / minutes:.0%})"
      f" | 15-min aggregates: {len(summary)} messages ({len(summary) / minutes:.1%})")
peak = summary[:, 2].argmax()
print(f"aggregates still show the incident: window {peak * 15 // 60:02d}:{peak * 15 % 60:02d}, max {summary[peak, 2]:.1f} °C")
```

```text
raw: 1440 messages | deadband 0.3 °C: 40 messages (3%) | 15-min aggregates: 96 messages (6.7%)
aggregates still show the incident: window 15:45, max 9.0 °C
```

- **Deadband / report-on-change**: send only significant changes (plus a periodic heartbeat so silence isn't ambiguous).
- **Aggregation**: min/mean/max/count per window keeps the shape of the data at a fraction of the volume.
- **Downsampling** for high-rate signals; send **features** (RMS, peak, frequency spectrum bands for vibration) instead of raw waveforms.
- **Compression** and compact encodings (lesson 2.3).
- **Events**: send "door opened 15:00–15:59, peak 9.1 °C" rather than streams.

## Local anomaly detection

Detecting problems at the edge gives instant alarms even offline. A simple, robust method is an **exponentially weighted moving average** (EWMA) with a control band:

```python
import numpy as np

rng = np.random.default_rng(12)
minutes = 24 * 60
temp = 4.0 + 0.4 * np.sin(np.linspace(0, 6 * np.pi, minutes)) + rng.normal(0, 0.05, minutes)
temp[900:960] += np.linspace(0, 5, 60)
temp[960:1000] = temp[959] - np.linspace(0, 5, 40)

alpha, k = 0.05, 4.0                 # smoothing factor; alarm if more than k "sigmas" from the smoothed baseline
mean, var, alarms, in_alarm = temp[0], 0.01, [], False
for i, x in enumerate(temp):
    resid = x - mean
    sigma = var ** 0.5
    anomalous = abs(resid) > k * max(sigma, 0.05) or x > 8.0     # statistical rule plus a hard food-safety limit
    if anomalous and not in_alarm:
        alarms.append((i, round(float(x), 2))); in_alarm = True
    elif not anomalous and in_alarm and abs(resid) < 2 * max(sigma, 0.05):
        in_alarm = False
    if not anomalous:                                          # don't learn the anomaly into the baseline
        mean += alpha * resid
        var = (1 - alpha) * (var + alpha * resid ** 2)
print("alarms (minute, °C):", [(f"{i // 60:02d}:{i % 60:02d}", v) for i, v in alarms])
print(f"baseline at end of day: {mean:.2f} °C ± {var ** 0.5:.2f}")
```

```text
alarms (minute, °C): [('15:02', 3.92)]
baseline at end of day: 3.91 °C ± 0.10
```

The alarm fires within minutes of the door opening at 15:00, long before the hard 8 °C limit, and the baseline doesn't absorb the anomaly. Real deployments add **hysteresis** (to avoid flapping alarms), minimum durations, and per-device tuning; more advanced options include seasonal baselines and ML models (lesson 3.3).

## Cost impact

Fewer messages mean less cellular data, more LoRaWAN capacity, longer battery life (fewer transmissions) and smaller cloud bills (ingestion and storage are priced per message and per GB). Keep **raw data locally** for a while (a rolling buffer) so engineers can request it after an event.

## Common mistakes

- **Deadband without heartbeats**, so a dead sensor looks like a stable one.
- **Averages only**, hiding peaks (send min and max too).
- **Thresholds without hysteresis**, causing alarm storms.
- **Baselines that learn anomalies** and stop alarming.
- **Throwing raw data away** that's needed for investigations.

## Try it

A vibration sensor samples at 5 kHz on a pump. Data goes over LTE-M. What would you send?

Possible answer: compute features locally every few seconds (RMS acceleration, peak, crest factor, energy in frequency bands around the running speed and bearing frequencies from an FFT) and send them every minute as a compact message, plus immediate events when features exceed baselines; keep a rolling buffer of raw waveforms (for example the last hour) on the gateway and upload a raw snapshot on request or when an anomaly is detected.

## Summary

- Reduce data with deadbands plus heartbeats, windowed aggregates (min/mean/max), downsampling, features and events.
- Detect anomalies at the edge with robust baselines (EWMA bands), hard limits, hysteresis and no learning from anomalies.
- Less data saves energy, bandwidth and cloud cost; keep recent raw data locally for investigations.

## Key terms

- **Deadband:** A band within which changes aren't reported.
- **Heartbeat:** A periodic message showing a device is alive.
- **Aggregation window:** The time period summarised into one message.
- **EWMA:** Exponentially weighted moving average.
- **Hysteresis:** Different thresholds for entering and leaving an alarm state.
- **Feature extraction:** Computing summary values from raw signals.
