---
title: "Flow data, Zeek and baselines"
module: 4
position: 3
minutes: 25
objectives:
  - Explain flow records and when they're better than full packet capture
  - Read Zeek's connection and DNS logs
  - Build a baseline of normal traffic
  - Spot beaconing and unusual transfers in flow data
skills: [network-traffic-analysis, security-monitoring]
sources:
  - title: "Zeek documentation: Logs"
    url: https://docs.zeek.org/en/master/logs/index.html
  - title: "RFC 7011: IPFIX protocol specification"
    url: https://www.rfc-editor.org/rfc/rfc7011
---

## Why this matters

Full packet capture of a whole network is expensive to store and mostly encrypted anyway. **Flow data** and **network metadata** keep the who, when, how long and how much for every connection, for weeks or months, at a fraction of the size. They answer questions such as "which machines talked to this IP last month?" and reveal patterns no single packet shows.

## Flow records

A **flow** summarises one conversation: the 5-tuple, start and end time, packets and bytes in each direction, and TCP flags. Routers, switches and firewalls export flows using **NetFlow** (Cisco's format) or the standard **IPFIX**; collectors store and search them.

Flows can't show content, but they show:

- which internal hosts talk to which external addresses, and how much;
- scans (one source, many destinations or ports);
- large outbound transfers (possible exfiltration);
- regular, repeated connections (possible malware beaconing).

## Zeek

**Zeek** is a network monitor that watches traffic (live or from a pcap) and writes detailed, structured logs per protocol:

```bash
zeek -r capture.pcap        # creates conn.log, dns.log, http.log, ssl.log, ... in the current folder
```

Main logs:

| Log | Contents |
| --- | --- |
| `conn.log` | Every connection: `ts`, `uid`, `id.orig_h`, `id.orig_p`, `id.resp_h`, `id.resp_p`, `proto`, `service`, `duration`, `orig_bytes`, `resp_bytes`, `conn_state` |
| `dns.log` | Queries, answers and response codes |
| `http.log` | Hosts, URIs, user agents, status codes (unencrypted HTTP) |
| `ssl.log` | TLS versions, server names, certificate details |
| `files.log`, `notice.log`, `weird.log` | Transferred files, Zeek's own notices, protocol oddities |

The `uid` links records about the same connection across logs. `zeek-cut` selects columns:

```bash
zeek-cut id.orig_h id.resp_h id.resp_p service orig_bytes < conn.log | sort | uniq -c | sort -rn | head
```

Zeek can also write JSON logs, which SIEMs ingest easily (lesson 5.3). Security platforms such as Security Onion bundle Zeek with Suricata and search tools.

## Baselines

You can only spot "unusual" if you know "usual". A **baseline** records normal behaviour, for example:

- which servers each zone talks to, and on which ports;
- typical daily traffic volume per host and per hour;
- which DNS resolvers, update servers and cloud services are used;
- when backups and other big scheduled transfers run.

Then look for deviations: a workstation talking SMB to other workstations (lateral movement), a server suddenly browsing the web, uploads at 3 a.m., connections to countries or networks you never use.

## Beaconing

Malware often "phones home" at regular intervals. A simple test: for each source–destination pair, measure the gaps between connections; very regular gaps are suspicious.

```python
import statistics
from collections import defaultdict

# (timestamp in seconds, source, destination)
flows = [
    (0, "10.10.10.21", "203.0.113.50"), (60, "10.10.10.21", "203.0.113.50"),
    (121, "10.10.10.21", "203.0.113.50"), (180, "10.10.10.21", "203.0.113.50"),
    (241, "10.10.10.21", "203.0.113.50"), (300, "10.10.10.21", "203.0.113.50"),
    (5, "10.10.10.34", "198.51.100.8"), (17, "10.10.10.34", "198.51.100.8"),
    (140, "10.10.10.34", "198.51.100.8"), (149, "10.10.10.34", "198.51.100.8"),
    (290, "10.10.10.34", "198.51.100.8"),
]

times = defaultdict(list)
for ts, src, dst in flows:
    times[(src, dst)].append(ts)

for (src, dst), ts in times.items():
    gaps = [b - a for a, b in zip(ts, ts[1:])]
    mean = statistics.mean(gaps)
    spread = statistics.pstdev(gaps)
    regular = len(gaps) >= 4 and spread < 0.1 * mean
    print(f"{src} -> {dst}: {len(ts)} connections, mean gap {mean:.1f}s, "
          f"spread {spread:.1f}s, {'REGULAR' if regular else 'irregular'}")
```

Output:

```text
10.10.10.21 -> 203.0.113.50: 6 connections, mean gap 60.0s, spread 0.9s, REGULAR
10.10.10.34 -> 198.51.100.8: 5 connections, mean gap 71.2s, spread 61.1s, irregular
```

Regular doesn't mean malicious: update checks, monitoring agents and chat apps also connect on schedules. A regular pattern to an unknown destination is a lead to investigate, not a verdict. Real malware also adds random "jitter" to its intervals, so real tools use more tolerant tests.

## Common mistakes

- **No baseline**, so every alert is a guess.
- **Keeping full packets but no metadata**, so you can't look back more than a few days.
- **Treating every regular connection as malware.**
- **Ignoring internal (east–west) traffic** and watching only the internet edge.

## Try it

From these `conn.log` summaries, which deserve a closer look?

```text
10.10.10.21 → 10.10.20.5:445   (workstation to file server), 200 MB, office hours
10.10.10.34 → 10.10.10.35:445  (workstation to workstation), many small connections
10.10.20.7  → 198.51.100.200:443 (database server to unknown address), 4 GB at 03:10
10.10.10.40 → 10.10.10.1:53    (DNS to internal resolver), all day
```

Possible answer: workstation-to-workstation SMB (possible lateral movement) and the database server sending 4 GB to an unknown external address at night (possible exfiltration). The other two look normal.

## Summary

- Flows (NetFlow/IPFIX) summarise connections cheaply and keep history.
- Zeek writes per-protocol logs (`conn`, `dns`, `http`, `ssl`) linked by `uid`.
- Baselines define normal; deviations are leads.
- Regular connection intervals can reveal beaconing, but need context.

## Key terms

- **Flow record:** A summary of one network conversation.
- **IPFIX / NetFlow:** Standards for exporting flow records.
- **Zeek:** A network monitoring tool that writes protocol logs.
- **Baseline:** A record of normal behaviour used to spot anomalies.
- **Beaconing:** Malware contacting its server at regular intervals.
- **East–west traffic:** Traffic between systems inside the network.
