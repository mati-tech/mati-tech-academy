---
title: Building timelines
module: 3
position: 3
minutes: 40
objectives:
  - Combine sources into a super timeline
  - Normalise times and time zones
  - Find the story in a timeline
skills: [forensic-timeline-reporting]
sources:
  - title: "Plaso (log2timeline) documentation"
    url: https://plaso.readthedocs.io/
  - title: "Timesketch: collaborative forensic timeline analysis"
    url: https://timesketch.org/
  - title: "SANS: Super timeline analysis"
    url: https://www.sans.org/blog/digital-forensic-sifting-super-timeline-analysis-and-creation/
---

## Why this matters

Individual artefacts answer small questions; a **timeline** answers the big one: what happened, in what order. Putting file system times, logs, browser history, registry entries and cloud events on one time axis reveals cause and effect (the phishing email at 09:12, the macro document opened at 09:14, the new process at 09:14:07, the outbound connection at 09:15) and shows gaps and contradictions that point to tampering or missing evidence. Timelines are also the clearest way to explain a case to non-technical readers.

## Super timelines

A **super timeline** merges events from many sources. Tools: **Plaso** (`log2timeline` extracts events from images, `psort` filters and sorts), **Timesketch** (collaborative search and tagging), and simpler CSV merges for small cases. The hard parts are:

- **Normalising time**: convert everything to UTC; record each source's zone and format (syslog without a year or zone, FAT and EXIF in local time, Windows FILETIME, Unix epoch, ISO 8601 with offsets).
- **Clock skew**: devices may be minutes off; measure and correct where possible.
- **Volume**: a full disk produces millions of events, so filter around **pivot points** (a known malicious file, a login, a reported time) and widen gradually.

## Merging sources by hand

The example merges four sources from a phishing case, each in its own format and time zone, into one UTC timeline:

```python
import datetime as dt
UTC = dt.timezone.utc; TRT = dt.timezone(dt.timedelta(hours=3))          # the laptop's local zone, UTC+03:00
events = []
# 1. email gateway log: ISO 8601 in UTC
for line in ["2026-11-24T06:12:40Z|from=billing@invoices-paypa1.com|to=ana@company.example|subject=Overdue invoice|attachment=INV-2291.docm"]:
    t, *rest = line.split("|"); events.append((dt.datetime.fromisoformat(t.replace("Z", "+00:00")), "email", " ".join([rest[0]] + rest[2:])))
# 2. file system (from the image): local time, no zone recorded
for t, path in [("2026-11-24 09:13:05", "created C:/Users/ana/Downloads/INV-2291.docm"),
                ("2026-11-24 09:14:11", "created C:/Users/ana/AppData/Roaming/update.exe")]:
    events.append((dt.datetime.fromisoformat(t).replace(tzinfo=TRT).astimezone(UTC), "filesystem", path))
# 3. Sysmon process creation (exported with UTC times)
for t, msg in [("2026-11-24 06:14:02.331", "WINWORD.EXE opened INV-2291.docm"),
               ("2026-11-24 06:14:09.870", "WINWORD.EXE -> powershell.exe -enc SQBFAFgA..."),
               ("2026-11-24 06:14:12.115", "powershell.exe -> update.exe")]:
    events.append((dt.datetime.fromisoformat(t).replace(tzinfo=UTC), "sysmon", msg))
# 4. firewall: Unix epoch seconds
for epoch, msg in [(1795500915, "10.0.4.31 -> 193.42.33.9:443 ALLOW (update.exe)"), (1795504500, "10.0.4.31 -> 193.42.33.9:443 ALLOW 48 MB out")]:
    events.append((dt.datetime.fromtimestamp(epoch, UTC), "firewall", msg))

events.sort()
start = events[0][0]
for t, src, msg in events:
    print(f"{t:%Y-%m-%d %H:%M:%S} UTC  +{str(t - start).split('.')[0]:>8}  {src:10} {msg}")
```

```text
2026-11-24 06:12:40 UTC  + 0:00:00  email      from=billing@invoices-paypa1.com subject=Overdue invoice attachment=INV-2291.docm
2026-11-24 06:13:05 UTC  + 0:00:25  filesystem created C:/Users/ana/Downloads/INV-2291.docm
2026-11-24 06:14:02 UTC  + 0:01:22  sysmon     WINWORD.EXE opened INV-2291.docm
2026-11-24 06:14:09 UTC  + 0:01:29  sysmon     WINWORD.EXE -> powershell.exe -enc SQBFAFgA...
2026-11-24 06:14:11 UTC  + 0:01:31  filesystem created C:/Users/ana/AppData/Roaming/update.exe
2026-11-24 06:14:12 UTC  + 0:01:32  sysmon     powershell.exe -> update.exe
2026-11-24 06:15:15 UTC  + 0:02:35  firewall   10.0.4.31 -> 193.42.33.9:443 ALLOW (update.exe)
2026-11-24 07:15:00 UTC  + 1:02:20  firewall   10.0.4.31 -> 193.42.33.9:443 ALLOW 48 MB out
```

Normalised, the story reads cleanly: a look-alike domain (`paypa1`) delivered a macro document; Ana saved it within half a minute and opened it about a minute after that; Word spawned encoded PowerShell, which dropped `update.exe` (the file system time, converted from local UTC+03:00, matches Sysmon within a second); `update.exe` connected out about a minute later and sent 48 MB about an hour later. Had the file system times been left in local time, they would have appeared three hours **after** the process events, an apparent contradiction caused only by time zones.

## Reading a timeline

- Start from a **pivot** and look before and after it.
- Look for **sequences** that tell cause and effect (download → open → child process → network).
- Look for **gaps** (missing logs, cleared events), **clusters** (many file changes in seconds: mass copying or encryption) and **out-of-order** times (timestomping, clock problems).
- **Tag** events as you go (evidence, context, benign) and keep notes on why.
- Distinguish **facts** (the event recorded X at time T) from **interpretations** (therefore the user did Y).

## Common mistakes

- **Mixing time zones** without normalising.
- **Drowning in volume** instead of filtering around pivots.
- **Ignoring clock skew** between devices.
- **Treating absence of evidence** as evidence of absence (logs may not exist).
- **Overstating sequence as causation** without supporting artefacts.

## Try it

A server's syslog says `Nov 29 03:14:07` (no year or zone); the firewall logs say `2026-11-29T00:14:09Z`; the server's time zone file shows `Europe/Istanbul`. Are these the same moment, and what else would you check?

Possible answer: Istanbul is UTC+03:00 with no daylight saving, so 03:14:07 local is 00:14:07 UTC: two seconds before the firewall entry, consistent with the same activity. Confirm the year from context (log rotation dates, file metadata), check the server's clock against NTP logs or a reference (skew), and confirm the firewall's clock too.

## Summary

- Timelines merge artefacts from many sources to show what happened in order.
- Normalise every source to UTC, record original zones and correct for clock skew.
- Work from pivots, look for sequences, gaps, clusters and anomalies, and separate facts from interpretation.

## Key terms

- **Super timeline:** A timeline combining many artefact sources.
- **Pivot point:** A known event from which analysis expands.
- **Clock skew:** Difference between a device's clock and true time.
- **Plaso / log2timeline:** Open-source tools for building super timelines.
- **Normalisation:** Converting times to a common format and zone.
