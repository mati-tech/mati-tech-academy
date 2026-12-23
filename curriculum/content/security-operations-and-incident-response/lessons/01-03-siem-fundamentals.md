---
title: SIEM fundamentals
module: 1
position: 3
minutes: 30
objectives:
  - Explain collection, parsing, normalisation and correlation
  - Write SIEM search queries
  - Build a simple dashboard
skills: [security-monitoring-detection]
sources:
  - title: "Elastic Common Schema (ECS)"
    url: https://www.elastic.co/guide/en/ecs/current/index.html
  - title: "Microsoft: Kusto Query Language (KQL) overview"
    url: https://learn.microsoft.com/en-us/kusto/query/
  - title: "Wazuh documentation"
    url: https://documentation.wazuh.com/current/index.html
---

## Why this matters

A SIEM is where SOC analysts spend most of their day: searching logs, investigating alerts and building detections. Different products use different query languages, but the concepts are the same everywhere. Learn them once and you can move between Splunk, Sentinel, Elastic and others.

## The SIEM pipeline

1. **Collection**: agents (Elastic Agent, Wazuh, Splunk forwarder, Azure Monitor Agent), syslog, cloud APIs.
2. **Parsing**: extract fields (time, host, user, IP, process) from raw text.
3. **Normalisation**: map fields to a common schema so `src_ip`, `SourceAddress` and `client.ip` all become one field. Examples: Elastic Common Schema (ECS), Splunk CIM, Microsoft ASIM, OCSF.
4. **Enrichment**: add context such as geolocation, asset owner, user department, threat intelligence matches.
5. **Storage and search**: indexed for fast queries over large volumes.
6. **Correlation and detection**: rules that match single events, sequences or aggregates over time.
7. **Alerting and cases**: alerts go to a queue or case management system.

## Query languages

The same question, "failed logons per account in the last hour, more than 20", in three SIEMs:

```text
Splunk SPL:
  index=wineventlog EventCode=4625 earliest=-1h | stats count by TargetUserName | where count > 20

Microsoft Sentinel KQL:
  SecurityEvent | where TimeGenerated > ago(1h) and EventID == 4625
  | summarize count() by TargetUserName | where count_ > 20

Elastic ES|QL:
  FROM logs-* | WHERE event.code == "4625" AND @timestamp > NOW() - 1 hour
  | STATS count = COUNT(*) BY user.name | WHERE count > 20
```

The pattern is always **filter → aggregate → threshold**. Learn one language well and the others follow.

## Correlation

Correlation links events that are harmless alone but suspicious together. This example normalises two sources and looks for a **sequence**: a new local admin followed within 10 minutes by a service installation on the same host.

```python
from datetime import datetime, timedelta

raw = [
    {"src": "wineventlog", "EventID": 4732, "Computer": "FIN-07", "MemberName": "tmpadmin", "TimeCreated": "2026-12-22T03:20:11Z"},
    {"src": "wineventlog", "EventID": 7045, "Computer": "FIN-07", "ServiceName": "UpdaterSvc", "TimeCreated": "2026-12-22T03:24:40Z"},
    {"src": "edr", "type": "process", "device": "fin-07", "cmd": "sc.exe start UpdaterSvc", "ts": "2026-12-22T03:24:41Z"},
    {"src": "wineventlog", "EventID": 7045, "Computer": "WEB-01", "ServiceName": "nginx", "TimeCreated": "2026-12-22T01:00:00Z"},
]

def normalise(e):                                    # map each source to one schema
    if e["src"] == "wineventlog":
        return {"time": datetime.fromisoformat(e["TimeCreated"].replace("Z", "+00:00")), "host": e["Computer"].lower(),
                "action": {4732: "group_add", 7045: "service_install"}.get(e["EventID"], "other"),
                "detail": e.get("MemberName") or e.get("ServiceName")}
    return {"time": datetime.fromisoformat(e["ts"].replace("Z", "+00:00")), "host": e["device"].lower(),
            "action": "process", "detail": e["cmd"]}

events = sorted(map(normalise, raw), key=lambda e: e["time"])
for a in events:
    if a["action"] != "group_add":
        continue
    for b in events:
        if b["host"] == a["host"] and b["action"] == "service_install" and timedelta(0) < b["time"] - a["time"] <= timedelta(minutes=10):
            print(f"CORRELATED ALERT on {a['host']}: '{a['detail']}' added to local admins, then service '{b['detail']}' "
                  f"installed {int((b['time'] - a['time']).total_seconds())} s later")
```

```text
CORRELATED ALERT on fin-07: 'tmpadmin' added to local admins, then service 'UpdaterSvc' installed 269 s later
```

Normalising host names (`FIN-07` vs `fin-07`) is what makes the join work. Real SIEMs express this as correlation rules or sequence queries (for example EQL `sequence by host.name`).

## Dashboards

Useful SOC dashboards answer operational questions: alerts by severity and status, top noisy rules, log source health (sources that stopped sending are often the first sign of trouble), authentication failures over time, and new admin accounts. Prefer a few actionable panels over a wall of charts.

## Common mistakes

- **No normalisation**, so each rule only works for one log source.
- **Searching "all time"** and overloading the SIEM.
- **No monitoring of log source health.**
- **Correlation windows** that are too short or too long.
- **Dashboards nobody looks at.**

## Try it

Write, in the filter → aggregate → threshold pattern, a query that finds hosts making more than 500 DNS queries to a single domain in an hour.

Possible answer (KQL-style): `DnsEvents | where TimeGenerated > ago(1h) | summarize n = count() by Computer, Name | where n > 500`. Then exclude known heavy domains (update servers, the company's own) to cut noise.

## Summary

- A SIEM collects, parses, normalises, enriches, stores and correlates logs, then raises alerts.
- Queries follow filter → aggregate → threshold in SPL, KQL, ES|QL and others.
- Correlation of normalised events finds suspicious sequences; dashboards should track alerts and log source health.

## Key terms

- **Normalisation:** Mapping fields from different sources to a common schema.
- **Enrichment:** Adding context to events.
- **Correlation rule:** A rule linking multiple events.
- **SPL / KQL:** Query languages of Splunk and Microsoft Sentinel.
- **Log source health:** Whether each source is still sending data.
