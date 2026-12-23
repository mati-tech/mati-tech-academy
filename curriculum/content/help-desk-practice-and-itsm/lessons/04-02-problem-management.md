---
title: Problem management
module: 4
position: 2
minutes: 30
objectives:
  - Find root causes
  - Manage known errors and workarounds
  - Prevent repeat incidents
skills: [itsm-processes]
sources:
  - title: "Wikipedia: Root cause analysis"
    url: https://en.wikipedia.org/wiki/Root_cause_analysis
  - title: "Wikipedia: Ishikawa diagram"
    url: https://en.wikipedia.org/wiki/Ishikawa_diagram
  - title: "Atlassian: Problem management"
    url: https://www.atlassian.com/incident-management/problem-management
---

## Why this matters

If the same printer jams twice a week, the same app crashes after every update, or VPN drops for the same branch every afternoon, fixing each incident separately wastes time forever. **Problem management** finds and removes the underlying causes, reducing the number of incidents and their impact. It's how a service desk stops being a fire brigade.

## Terms

- **Problem**: a cause, or potential cause, of one or more incidents.
- **Known error**: a problem that has been analysed but not yet resolved (cause known, or a workaround documented).
- **Workaround**: a way to reduce or eliminate the impact of an incident or problem without a full fix.
- **Known error database (KEDB)**: where known errors and workarounds live, linked to knowledge articles the desk uses.

## Three phases (ITIL 4)

1. **Problem identification**: trend analysis of incidents (top categories, repeat CIs), major incidents, monitoring, vendor advisories, the desk's observations.
2. **Problem control**: analyse causes, document workarounds, record known errors, prioritise by impact (how many incidents, how costly).
3. **Error control**: find and implement a permanent fix (usually through change enablement), or accept the risk if fixing costs more than it saves.

## Finding repeat incidents

```python
import pandas as pd

tickets = pd.DataFrame({
    "id": range(1, 17),
    "category": ["Printing", "VPN", "Printing", "Email", "VPN", "Printing", "1C", "VPN", "Printing", "VPN", "Email", "Printing", "VPN", "1C", "Printing", "VPN"],
    "ci": ["PRN-3F-01", "VPN-GW", "PRN-3F-01", "MBX", "VPN-GW", "PRN-2F-04", "1C-APP", "VPN-GW", "PRN-3F-01", "VPN-GW", "MBX", "PRN-3F-01", "VPN-GW", "1C-APP", "PRN-3F-01", "VPN-GW"],
    "site": ["HQ", "Kazan", "HQ", "HQ", "Kazan", "HQ", "HQ", "Kazan", "HQ", "Kazan", "HQ", "HQ", "Kazan", "HQ", "HQ", "Novosibirsk"],
    "hour": [10, 15, 11, 9, 16, 14, 10, 15, 12, 16, 13, 10, 15, 9, 11, 15],
    "minutes_spent": [20, 35, 15, 10, 40, 25, 30, 30, 20, 45, 15, 20, 35, 25, 15, 30],
})
repeat = (tickets.groupby(["category", "ci"]).agg(incidents=("id", "count"), hours_spent=("minutes_spent", lambda m: m.sum() / 60))
          .query("incidents >= 3").sort_values("incidents", ascending=False).round(1))
print(repeat, "\n")
vpn = tickets[tickets["ci"] == "VPN-GW"]
print("VPN incidents by site:", vpn["site"].value_counts().to_dict(), "| by hour:", vpn["hour"].value_counts().sort_index().to_dict())
```

```text
                    incidents  hours_spent
category ci                               
VPN      VPN-GW             6          3.6
Printing PRN-3F-01          5          1.5 

VPN incidents by site: {'Kazan': 5, 'Novosibirsk': 1} | by hour: {15: 4, 16: 2}
```

Six VPN incidents, five of them from Kazan and all between 15:00 and 16:59, point to a pattern worth a problem record (bandwidth saturation from a daily backup job? a certificate renewal? an ISP issue?). Five incidents on one third-floor printer suggest hardware wear.

## Root cause analysis techniques

- **5 whys**: keep asking why until you reach a cause you can act on. "VPN drops → the tunnel times out → the branch link is saturated → the backup of the Kazan file server runs at 15:00 → it was moved from night to day after a schedule change."
- **Ishikawa (fishbone) diagram**: brainstorm causes by category (people, process, technology, environment, suppliers).
- **Timeline analysis** for major incidents: what changed, when, who noticed.
- **Change correlation**: many incidents follow changes; check the change log first.
- **Kepner-Tregoe "is / is not"**: what is affected vs what isn't (Kazan, not Moscow; afternoon, not morning).

Focus on **contributing factors in systems and processes**, not blaming individuals ("human error" is a starting point for analysis, not a cause).

## Working with the desk

The service desk feeds problem management (patterns, repeat calls) and benefits from it (documented workarounds, fewer incidents). Agents should link incidents to open problems so impact is visible, and use known error articles to resolve quickly.

## Common mistakes

- **No problem management at all**: endless repeat incidents.
- **Stopping at the first "why"** or at "user error".
- **Known errors not shared** with the desk.
- **Problems without owners or priorities.**
- **Fixes implemented without change control**, causing new incidents.

## Try it

Write a problem record for the Kazan VPN pattern.

Possible answer: Title: "Kazan branch VPN disconnections 15:00–16:00 daily". Impact: 6 incidents in two weeks (5 from Kazan), about 3.6 hours of desk time plus lost staff time. Linked incidents: listed. Known error / workaround: reconnect after 16:00 or use mobile hotspot for urgent work (knowledge article KB-231). Investigation: check the branch link utilisation and scheduled jobs; the file server backup was moved to 15:00 on 1 December. Proposed fix: move backup to 02:00 or apply QoS (change request). Owner: network team; target date; review after one week of monitoring.

## Summary

- Problems are causes of incidents; known errors have documented workarounds in a KEDB.
- Identify problems from trends and major incidents, control them with analysis and workarounds, and fix them through change.
- Use 5 whys, fishbone diagrams, timelines, change correlation and is/is-not analysis, focusing on systems rather than blame.

## Key terms

- **Problem:** A cause or potential cause of incidents.
- **Known error:** A problem with an analysed cause and/or documented workaround.
- **KEDB:** Known error database.
- **Root cause analysis:** Methods to find underlying causes.
- **Fishbone diagram:** A cause-and-effect brainstorming diagram.
