---
title: Network investigation
module: 3
position: 2
minutes: 30
objectives:
  - Analyse traffic with Wireshark and Zeek logs
  - Detect beaconing and exfiltration
  - Use DNS and proxy logs
skills: [security-investigation-forensics]
sources:
  - title: "Zeek documentation"
    url: https://docs.zeek.org/en/master/
  - title: "Wireshark user's guide"
    url: https://www.wireshark.org/docs/wsug_html_chunked/
  - title: "MITRE ATT&CK: Command and Control"
    url: https://attack.mitre.org/tactics/TA0011/
---

## Why this matters

Malware has to talk to its operator, and stolen data has to leave the network. Even with encryption hiding the content, the **pattern** of connections (when, how often, to where, how much) reveals command-and-control (C2) and exfiltration. Network data also helps scope an incident: which other hosts talked to the same server?

## Network data sources

| Source | Gives you |
|---|---|
| **Full packet capture** (Wireshark, tcpdump) | Everything, but huge; for short, targeted captures |
| **Zeek logs** | Compact connection, DNS, HTTP, TLS, file and SSL certificate records |
| **NetFlow / IPFIX** | Who talked to whom, how much and when, without content |
| **DNS logs** | Every domain looked up, even for encrypted traffic |
| **Proxy and firewall logs** | URLs, user agents, allowed and blocked connections |
| **IDS** (Suricata, Snort) | Signature alerts on known malicious traffic |

Zeek's `conn.log` has fields such as `ts`, `id.orig_h`, `id.resp_h`, `id.resp_p`, `proto`, `duration`, `orig_bytes`, `resp_bytes`; `dns.log` has `query` and `answers`; `ssl.log` has `server_name` (SNI) and certificate details; JA3/JA4 fingerprints identify TLS clients.

## Beaconing

C2 implants often "check in" at regular intervals (for example every 60 seconds with some random jitter). Humans don't browse that regularly. Measuring the regularity of connection intervals finds beacons:

```python
import random, statistics

random.seed(5)
def beacon(start, interval, jitter, n):
    t, out = start, []
    for _ in range(n):
        t += interval * (1 + random.uniform(-jitter, jitter))
        out.append(t)
    return out

flows = {
    ("10.0.0.23", "198.51.100.7"): beacon(0, 60, 0.1, 120),             # implant: 60 s ± 10%
    ("10.0.0.31", "update.vendor.example"): beacon(0, 3600, 0.02, 4),   # software update check, too few to judge
    ("10.0.0.40", "news.example"): sorted(random.uniform(0, 7200) for _ in range(90)),   # a person browsing
}

for (src, dst), times in flows.items():
    gaps = [b - a for a, b in zip(times, times[1:])]
    if len(gaps) < 10:
        print(f"{src} -> {dst:22} {len(times):3} connections: too few to score")
        continue
    cv = statistics.stdev(gaps) / statistics.mean(gaps)       # coefficient of variation: low = regular
    verdict = "LIKELY BEACON" if cv < 0.2 else "irregular (human-like)"
    print(f"{src} -> {dst:22} {len(times):3} connections, mean gap {statistics.mean(gaps):6.1f} s, CV {cv:.2f} -> {verdict}")
```

```text
10.0.0.23 -> 198.51.100.7           120 connections, mean gap   60.0 s, CV 0.06 -> LIKELY BEACON
10.0.0.31 -> update.vendor.example    4 connections: too few to score
10.0.0.40 -> news.example            90 connections, mean gap   79.9 s, CV 0.98 -> irregular (human-like)
```

Legitimate software (update checks, telemetry, monitoring agents) also beacons, so combine regularity with other signals: rare destination across the organisation, newly registered domain, unusual process, small and constant payload sizes, self-signed or odd certificates.

## DNS

DNS is visible even when traffic is encrypted:

- **Newly registered or rare domains**, and lookups of known malicious domains.
- **DGA** (domain generation algorithm) domains: random-looking names (`xk2j9qv7pz.info`) with many NXDOMAIN failures.
- **DNS tunnelling**: very long subdomains or many unique subdomains under one domain (`aGVsbG8gd29ybGQ.data.attacker.example`), high TXT query volumes.
- Hosts using external DNS servers directly, bypassing corporate DNS.

## Exfiltration

Look for unusual **volume** (a workstation uploading gigabytes), unusual **destinations** (personal cloud storage, file-sharing sites, foreign hosting), unusual **times** (night-time transfers), and tools like `rclone`, `MEGAsync` or `WinSCP` on endpoints. Compare `orig_bytes` (sent) with `resp_bytes` (received): normal browsing downloads far more than it uploads.

## Wireshark in investigations

For a capture: start with **Statistics → Conversations** and **Protocol Hierarchy**; filter with display filters such as `ip.addr == 198.51.100.7`, `dns`, `http.request`, `tls.handshake.extensions_server_name`; use **Follow TCP Stream** for clear-text protocols; export transferred files with **File → Export Objects**.

## Common mistakes

- **Relying only on IDS signatures**, missing new C2.
- **No DNS logging.**
- **Treating encrypted traffic as invisible**: metadata still tells a story.
- **Full packet capture everywhere** with no time to analyse it.
- **Forgetting internal traffic** (lateral movement over SMB, RDP and WinRM).

## Try it

`conn.log` shows a workstation sent 4.2 GB to an IP in a hosting provider between 01:00 and 03:00, with almost no data received. What else do you check?

Possible answer: DNS and TLS SNI for that IP (which domain, for example a cloud storage service), the process making the connections on the endpoint (EDR or Sysmon 3: `rclone`?), the user's activity at that time, which files were read beforehand, and whether other hosts contacted the same destination. This pattern strongly suggests exfiltration, often before ransomware.

## Summary

- Use Zeek, NetFlow, DNS, proxy, firewall and IDS data; full captures for targeted analysis.
- Detect beaconing by regular intervals combined with rarity and other signals; DNS reveals DGAs, tunnelling and new domains.
- Spot exfiltration by volume, direction, destination and time, and always check internal lateral traffic.

## Key terms

- **Command and control (C2):** Communication between malware and its operator.
- **Beaconing:** Regular check-in connections from an implant.
- **Zeek:** A network monitoring tool producing structured logs.
- **DGA:** Domain generation algorithm.
- **DNS tunnelling:** Hiding data in DNS queries.
- **Exfiltration:** Unauthorised transfer of data out of a network.
