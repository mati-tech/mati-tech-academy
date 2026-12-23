---
title: Patch and update management
module: 3
position: 2
minutes: 35
objectives:
  - Design update rings and deadlines
  - Measure patch compliance
  - Handle emergency patches
skills: [patch-application-management]
sources:
  - title: "NIST SP 800-40 Rev. 4: Guide to enterprise patch management planning"
    url: https://csrc.nist.gov/pubs/sp/800/40/r4/final
  - title: "Microsoft Learn: Windows Update for Business rings in Intune"
    url: https://learn.microsoft.com/en-us/mem/intune/protect/windows-10-update-rings
  - title: "CISA Known Exploited Vulnerabilities catalog"
    url: https://www.cisa.gov/known-exploited-vulnerabilities-catalog
---

## Why this matters

Unpatched software is one of the most common ways attackers get in. Microsoft releases security updates every month (Patch Tuesday, the second Tuesday), browsers update every few weeks, and critical vulnerabilities under active attack need fixing in days. Patching too slowly leaves doors open; patching everything at once risks breaking the whole company with one bad update. **Rings** balance the two.

## Update rings

A ring is a group of devices that receives updates at a set delay, with a **deadline** after which installation and restart are forced:

| Ring | Who | Deferral | Deadline | Purpose |
|---|---|---|---|---|
| 0 – Test | IT lab VMs and test devices | 0 days | 1 day | Catch obvious breakage |
| 1 – Pilot | IT staff and volunteers from each department (5%) | 0–2 days | 3 days | Real-world testing, app compatibility |
| 2 – Early | ~25% of users, representative mix | 5 days | 5 days | Broader validation |
| 3 – Broad | Everyone else | 7–10 days | 5 days | Fleet coverage |
| Exceptions | Critical systems (trading floor, medical devices) | Planned windows | Change-controlled | Business constraints |

With this design, a normal monthly update reaches all devices in about two to three weeks. Windows Update for Business, Windows Autopatch, Configuration Manager, WSUS, Jamf/DDM on Macs and other tools all implement the idea. **Pause** a ring if pilot finds a problem; **roll back** quality updates if needed.

## Measuring compliance

A patch is only "deployed" when it's **installed and the device restarted**. Measure the share of active devices at the current patch level by ring and over time:

```python
import numpy as np
import pandas as pd

rng = np.random.default_rng(5)
n = 1200
fleet = pd.DataFrame({
    "ring": rng.choice(["1-pilot", "2-early", "3-broad"], n, p=[0.05, 0.25, 0.70]),
    "last_seen_days": np.where(rng.random(n) < 0.06, rng.integers(15, 120, n), rng.integers(0, 3, n)),
})
# Days after release when each device installed and restarted; ring deferrals of 0/5/10 days, deadline 5 days after offer
offer = fleet["ring"].map({"1-pilot": 0, "2-early": 5, "3-broad": 10})
fleet["installed_day"] = offer + np.minimum(rng.exponential(1.5, n), 5) + rng.exponential(0.3, n)
stubborn = rng.random(n) < 0.03                                      # failing installs (disk full, servicing errors)
fleet.loc[stubborn, "installed_day"] = np.inf
fleet.loc[fleet["last_seen_days"] > 14, "installed_day"] = np.inf    # offline devices can't patch

active = fleet[fleet["last_seen_days"] <= 14]
print("share of ACTIVE devices patched, by days since release")
for day in [3, 7, 14, 21, 28]:
    by_ring = active.groupby("ring")["installed_day"].apply(lambda s: (s <= day).mean())
    print(f"  day {day:>2}: " + "  ".join(f"{r} {v:5.1%}" for r, v in by_ring.items()) + f"   all {(active['installed_day'] <= day).mean():5.1%}")
print(f"\nactive devices still unpatched at day 28: {(active['installed_day'] > 28).sum()}  (investigate install errors)")
print(f"devices not seen for > 14 days (excluded above, can't patch): {(fleet['last_seen_days'] > 14).sum()}")
```

```text
share of ACTIVE devices patched, by days since release
  day  3: 1-pilot 78.9%  2-early  0.0%  3-broad  0.0%   all  5.0%
  day  7: 1-pilot 97.2%  2-early 69.2%  3-broad  0.0%   all 23.7%
  day 14: 1-pilot 97.2%  2-early 96.5%  3-broad 89.9%   all 92.0%
  day 21: 1-pilot 97.2%  2-early 96.5%  3-broad 97.1%   all 97.0%
  day 28: 1-pilot 97.2%  2-early 96.5%  3-broad 97.1%   all 97.0%

active devices still unpatched at day 28: 34  (investigate install errors)
devices not seen for > 14 days (excluded above, can't patch): 74
```

Two numbers matter beyond the headline: devices that keep failing (investigate errors such as low disk space or broken servicing stacks), and devices that haven't been online (they're unpatched and probably need a conversation, or are lost). Report both; excluding inactive devices from the percentage without mentioning them hides risk.

## Prioritising

Not every update is equally urgent. Prioritise with:

- **Known exploitation**: the CISA KEV catalogue and vendor advisories flag vulnerabilities attacked in the wild; national CERTs (in Russia, the FSTEC BDU database and NKTsKI bulletins) publish similar information.
- **Severity** (CVSS) and **exploit likelihood** (EPSS).
- **Exposure**: internet-facing apps, browsers, email clients, VPN clients, and office apps first.
- **Asset criticality**.

## Emergency patches

For an actively exploited critical vulnerability (for example in a browser or the OS), use an expedited path: test on ring 0 within hours, then deploy to all rings with short deadlines (1–2 days), communicate to users about restarts, and track compliance daily. Have this process written down before you need it, and apply **mitigations** (disable a feature, block at the firewall) where a patch isn't available yet.

## Beyond the OS

- **Third-party apps**: browsers, PDF readers, Java, Zoom, 7-Zip; often the biggest gap.
- **Office/Microsoft 365 Apps** update channels (Current, Monthly Enterprise, Semi-Annual).
- **macOS and mobile** OS updates with deadlines.
- **Drivers and firmware** (lesson 3.3).

## Common mistakes

- **Counting "approved" instead of "installed and restarted"**.
- **Ignoring offline devices** in reports.
- **No deadlines**, so users postpone restarts for months.
- **One big ring** for everyone.
- **Patching only Windows** while third-party apps stay years old.

## Try it

Your monthly report says "98% patch compliance" but a vulnerability scan finds 140 vulnerable devices. How can both be true?

Possible answer: the 98% may count only devices that checked in recently (offline devices excluded), measure only OS updates (not third-party apps or Office), count "approved/downloaded" rather than "installed and restarted", or exclude devices outside the management tool (unenrolled devices); the scanner sees what's actually vulnerable. Align the metrics: include all known devices, separate OS/app/driver compliance, and reconcile with the scanner.

## Summary

- Rings (test, pilot, early, broad) with deferrals and deadlines balance speed and safety; pause and roll back when pilots find problems.
- Measure installed-and-restarted compliance by ring over time, and report failing and offline devices explicitly.
- Prioritise by active exploitation, severity, exposure and criticality; keep a written emergency patch process; include third-party apps, Office, macOS, mobile, drivers and firmware.

## Key terms

- **Update ring:** A group receiving updates with a set delay.
- **Deferral / deadline:** Delay before offering an update / time after which installation is forced.
- **Patch compliance:** Share of devices with required updates installed.
- **Patch Tuesday:** Microsoft's monthly security update release.
- **KEV:** Known Exploited Vulnerabilities catalogue.
