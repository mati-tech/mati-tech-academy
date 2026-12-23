---
title: Deploying and operating fleets
module: 6
position: 1
minutes: 30
objectives:
  - Plan installation and commissioning
  - Monitor fleet health with metrics
  - Run IoT operations and support
skills: [iot-security-operations, iot-architecture-connectivity]
sources:
  - title: "Google SRE book: Monitoring distributed systems"
    url: https://sre.google/sre-book/monitoring-distributed-systems/
  - title: "Memfault: IoT device observability"
    url: https://memfault.com/
  - title: "Wikipedia: Received signal strength indicator"
    url: https://en.wikipedia.org/wiki/Received_signal_strength_indicator
---

## Why this matters

Most IoT projects that fail do so after the pilot: devices installed badly, batteries dying early, sensors silently drifting, nobody noticing that 8% of the fleet hasn't reported in a week. Operating thousands of devices in the field is a discipline of its own, combining logistics, monitoring, support and continuous improvement.

## Deployment

- **Site survey**: radio coverage, power, mounting points, environmental conditions (temperature, moisture, vibration), physical security.
- **Installation guides** with photos; installers record device ID, exact location, mounting and photo in a mobile app (scanning a QR code).
- **Commissioning checks** before the installer leaves: device connected, signal quality acceptable, readings plausible, correct asset mapping.
- **Pilot first**: 1–5% of the planned fleet in representative sites for weeks; measure battery drain, data completeness and failures before scaling.

## Fleet health metrics

Treat devices like servers: monitor **connectivity** (last seen, data completeness), **radio quality** (RSSI, SNR), **battery** (voltage, predicted life), **firmware versions**, **resets and crashes**, and **data plausibility**.

```python
import numpy as np
import pandas as pd

rng = np.random.default_rng(8)
n = 500
fleet = pd.DataFrame({
    "device": [f"m-{i:04d}" for i in range(n)],
    "site": rng.choice(["Kazan", "Moscow", "Ufa", "Samara"], n),
    "hours_since_seen": np.where(rng.random(n) < 0.05, rng.uniform(25, 400, n), rng.uniform(0, 1.2, n)),
    "battery_mv": rng.normal(3000, 80, n).round(),
    "rssi_dbm": rng.normal(-95, 9, n).round(),
    "resets_7d": rng.poisson(0.3, n),
    "fw": rng.choice(["2.4.1", "2.3.0", "2.1.7"], n, p=[0.8, 0.17, 0.03]),
})
fleet.loc[fleet.sample(12, random_state=1).index, "resets_7d"] += 15        # a crash loop on some devices

issues = {
    "offline > 24 h": fleet["hours_since_seen"] > 24,
    "battery < 2850 mV": fleet["battery_mv"] < 2850,
    "weak signal < -115 dBm": fleet["rssi_dbm"] < -115,
    "crash loop (> 10 resets/7d)": fleet["resets_7d"] > 10,
    "outdated fw 2.1.7 (known vuln)": fleet["fw"] == "2.1.7",
}
summary = pd.DataFrame({k: v for k, v in issues.items()}).assign(site=fleet["site"]).groupby("site").sum()
summary.loc["total"] = summary.sum()
print(summary.T)
healthy = ~pd.DataFrame(issues).any(axis=1)
print(f"\nhealthy devices: {healthy.sum()} of {n} ({healthy.mean():.1%})")
```

```text
site                            Kazan  Moscow  Samara  Ufa  total
offline > 24 h                      1       7       3    5     16
battery < 2850 mV                   5       5       7    6     23
weak signal < -115 dBm              2       1       0    0      3
crash loop (> 10 resets/7d)         3       4       1    4     12
outdated fw 2.1.7 (known vuln)      4       6       3    5     18

healthy devices: 434 of 500 (86.8%)
```

A report like this turns into a work queue: offline devices need site visits or investigation, low batteries need scheduled replacement, crash-looping devices point to a firmware bug (check whether they share a version or hardware revision), and outdated firmware needs an update campaign.

## Operations

- **Alerting** on fleet-level symptoms (offline rate rising at one site suggests a gateway or network problem) rather than paging for every single device.
- **Remote diagnostics**: logs, core dumps and metrics from devices (Memfault, Golioth, platform tools).
- **Field service**: scheduled maintenance routes (batteries, calibration), spare devices, RMA process for failures.
- **Support**: tier 1 handles customer questions with dashboards; escalation to engineering for firmware bugs.
- **Change management** for firmware and configuration (lesson 5.3).
- **Cost tracking**: connectivity, cloud, field visits per device per year.
- **End of life**: plan replacement waves, network sunsets and decommissioning.

## Common mistakes

- **Scaling before the pilot proves** battery life and data completeness.
- **No installation records**, so nobody can find devices later.
- **Monitoring data but not device health.**
- **Alert storms** for individual devices.
- **Field visits as the only fix**, very expensive at scale.

## Try it

After installing 3,000 sensors, data completeness at one site drops from 99% to 60% overnight while other sites are fine. How do you investigate?

Possible answer: a site-wide drop suggests shared infrastructure rather than individual devices: check the site's gateways (online? power? backhaul connectivity?), LoRaWAN or network server logs for that gateway, recent changes (firmware, configuration, network changes by the customer's IT, new radio interference or building works), and whether devices' RSSI changed. Fix the shared cause first, then confirm completeness recovers and store-and-forward backfills data.

## Summary

- Deploy with site surveys, guided installation, commissioning checks and a representative pilot.
- Monitor fleet health: connectivity, signal, battery, firmware, resets and plausibility; turn reports into work queues.
- Run operations with fleet-level alerting, remote diagnostics, field service, support processes and lifecycle planning.

## Key terms

- **Commissioning:** Verifying a device works correctly at installation.
- **Data completeness:** Share of expected readings actually received.
- **RSSI / SNR:** Signal strength / signal-to-noise ratio.
- **Crash loop:** A device repeatedly resetting.
- **RMA:** Return merchandise authorisation for faulty devices.
