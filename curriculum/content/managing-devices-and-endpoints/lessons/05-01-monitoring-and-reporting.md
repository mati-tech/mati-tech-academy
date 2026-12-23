---
title: Monitoring and reporting
module: 5
position: 1
minutes: 30
objectives:
  - Collect endpoint health data
  - Build compliance and inventory reports
  - Spot problems from fleet data
skills: [endpoint-provisioning-configuration, patch-application-management]
sources:
  - title: "Microsoft Learn: Endpoint analytics"
    url: https://learn.microsoft.com/en-us/mem/analytics/overview
  - title: "osquery documentation"
    url: https://osquery.readthedocs.io/
  - title: "Microsoft Learn: Intune reports"
    url: https://learn.microsoft.com/en-us/mem/intune/fundamentals/reports
---

## Why this matters

With thousands of devices you can't wait for users to complain. Fleet data shows problems early: a driver update making one model crash, a new app slowing boot times, a site where devices stop checking in. It also answers management questions with numbers instead of impressions, and gives auditors evidence.

## What to collect

| Area | Examples | Sources |
|---|---|---|
| Inventory | Model, serial, OS build, disk, RAM, user | MDM, Configuration Manager, osquery |
| Compliance | Encryption, patch level, security agents, policy status | MDM, EDR |
| Reliability | Crashes (BSOD, app crashes), restarts, boot and sign-in times | Endpoint analytics, Windows event logs, OEM tools |
| Performance | CPU/memory pressure, disk health, battery capacity | Endpoint analytics, OEM tools |
| Apps | Installed versions, failed installs, usage | MDM app reports, inventory |
| Experience | Tickets per device, satisfaction | Service desk, digital experience tools (DEX) |

**osquery** exposes operating system data as SQL tables on Windows, macOS and Linux (`SELECT name, version FROM programs WHERE name LIKE '%Java%'`), useful for ad-hoc fleet questions.

## Finding problems in fleet data

Group by attributes (model, OS build, driver version, site, app version) and look for outliers. Here, crash rates by model and BIOS version reveal a bad firmware release:

```python
import numpy as np
import pandas as pd

rng = np.random.default_rng(14)
n = 2000
df = pd.DataFrame({
    "model": rng.choice(["EliteBook 840 G9", "EliteBook 840 G8", "ThinkPad T14 G3", "OptiPlex 7010"], n, p=[0.35, 0.25, 0.25, 0.15]),
    "boot_s": rng.normal(38, 8, n).clip(15),
})
df["bios"] = np.where(df["model"] == "EliteBook 840 G9", rng.choice(["U70 1.12", "U70 1.14"], n, p=[0.4, 0.6]), "current")
base_rate = 0.15                                               # crashes per device per 30 days
df["crashes_30d"] = rng.poisson(base_rate, n) + np.where(df["bios"] == "U70 1.14", rng.poisson(1.1, n), 0)
df.loc[df["model"] == "OptiPlex 7010", "boot_s"] += 25        # desktops with HDD-era images boot slowly

report = (df.groupby(["model", "bios"])
            .agg(devices=("crashes_30d", "size"), crashes_per_device=("crashes_30d", "mean"),
                 share_with_crash=("crashes_30d", lambda s: (s > 0).mean()), median_boot_s=("boot_s", "median"))
            .sort_values("crashes_per_device", ascending=False))
print(report.round(2).to_string())
fleet = df["crashes_30d"].mean()
worst = report.index[0]
print(f"\nfleet average {fleet:.2f} crashes/device; {worst[0]} with BIOS {worst[1]} is {report.iloc[0]['crashes_per_device'] / base_rate:.0f}x the normal rate")
```

```text
                           devices  crashes_per_device  share_with_crash  median_boot_s
model            bios                                                                  
EliteBook 840 G9 U70 1.14      433                1.16              0.66          38.20
                 U70 1.12      280                0.18              0.16          38.44
EliteBook 840 G8 current       456                0.16              0.14          39.05
ThinkPad T14 G3  current       535                0.15              0.15          38.50
OptiPlex 7010    current       296                0.14              0.14          63.70

fleet average 0.37 crashes/device; EliteBook 840 G9 with BIOS U70 1.14 is 8x the normal rate
```

The next step is to pause the BIOS 1.14 rollout (lesson 3.3), check the OEM's advisories, and test 1.12 or a newer release on affected devices. The slow-booting desktop model is a separate finding: check disk type and startup apps.

## Good reports

- **Audience-specific**: daily operational views (failures, non-compliant devices, stale devices) for the endpoint team; monthly trends and risks for IT management; evidence packs for auditors.
- **Actionable**: every number links to a list of devices and an owner.
- **Honest denominators**: say what's included (active devices only? all known?).
- **Trends**, not just snapshots: is compliance improving?
- **Automated**: scheduled exports or APIs into a dashboard (Power BI, Grafana), not manual spreadsheets.

Typical monthly KPIs: share of devices compliant; patch compliance by ring at day 14 and 28; encryption coverage; EDR coverage; devices with stale check-in; average boot and sign-in time; crash rate; provisioning success rate and time; tickets per 100 devices.

## Common mistakes

- **Collecting everything and looking at nothing.**
- **Fleet averages hiding a bad subgroup** (always break down by model, version, site).
- **Reports without owners or actions.**
- **Changing definitions** between months, so trends are meaningless.
- **Ignoring privacy**: usage and performance data about individuals needs a legal basis and transparency.

## Try it

Sign-in times rose from 25 to 70 seconds for some users after last week's changes. How do you find the cause?

Possible answer: compare sign-in times by group: device model, OS build, policies and apps assigned last week, site/network; check whether affected devices share a new app (for example a login script or a startup app), a new GPO/profile, or a network drive mapping to an unreachable server; use Endpoint analytics startup and sign-in breakdowns and event logs (Group Policy operational log timing) on a sample device; roll back or fix the change and confirm with the same metric.

## Summary

- Collect inventory, compliance, reliability, performance, app and experience data from MDM, EDR, analytics tools, osquery and the service desk.
- Find problems by breaking fleet data down by model, version, site and recent change.
- Build audience-specific, actionable, honestly defined and automated reports with trends and owners.

## Key terms

- **Endpoint analytics:** Tools measuring device performance and reliability.
- **osquery:** A tool exposing OS data as SQL tables.
- **DEX:** Digital employee experience monitoring.
- **KPI:** Key performance indicator.
- **Denominator:** The set of devices a percentage is calculated over.
