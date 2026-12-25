---
title: Detection and response architecture
module: 4
position: 1
minutes: 40
objectives:
  - Design telemetry collection and a detection pipeline
  - Size logging and plan retention
  - Map detection coverage to attacker techniques
skills: [security-architecture-design, security-architecture-assurance]
sources:
  - title: "NIST SP 800-92 Rev. 1 (draft): Cybersecurity log management planning guide"
    url: https://csrc.nist.gov/pubs/sp/800/92/r1/ipd
  - title: "MITRE ATT&CK data sources"
    url: https://attack.mitre.org/datasources/
  - title: "CISA: Best practices for event logging and threat detection"
    url: https://www.cisa.gov/resources-tools/resources/best-practices-event-logging-and-threat-detection
---

## Why this matters

Prevention eventually fails. What matters then is how fast you notice and how well you can investigate. Industry reports keep finding that many intrusions are discovered by outside parties (a regulator, a customer, the attacker's ransom note) rather than by the victim's own monitoring. Detection is an architecture problem: which telemetry exists, where it flows, how long it's kept, whether it can be trusted, and whether it covers the techniques attackers actually use.

## Telemetry sources

| Source | What it shows | Examples |
|---|---|---|
| Identity | Sign-ins, MFA, privilege changes, token use | IdP logs, AD security events (4624, 4672, 4728) |
| Endpoint | Processes, files, registry, network per host | EDR, Sysmon, auditd |
| Network | Connections, DNS, proxy, firewall | Flow logs, DNS logs, NDR |
| Cloud control plane | API calls, configuration changes | CloudTrail, Activity Log, audit logs of domestic clouds |
| Applications | Business events, authentication, errors | App audit logs, WAF, API gateway |
| Email and SaaS | Phishing, forwarding rules, sharing | Mail gateway, SaaS audit logs |

## The pipeline

1. **Collect** with agents and APIs; normalise to a common schema (OCSF, Elastic Common Schema).
2. **Transport** reliably (buffering, back-pressure, integrity).
3. **Store** in hot (searchable, recent) and cold (cheap, long retention) tiers; make logs **immutable** and in a separate security account or system.
4. **Detect**: SIEM rules, correlation, anomaly detection, EDR detections; detection-as-code with tests.
5. **Respond**: triage, case management, SOAR playbooks (isolate host, disable account, revoke tokens).
6. **Learn**: post-incident reviews feed new detections.

## Sizing and retention

Logging costs real money; architects estimate it up front:

```python
sources = [  # name, count, events per second each, average bytes per event
    ("Windows endpoints (EDR + Sysmon)", 3000, 2.0, 900),
    ("Linux servers (auditd)", 400, 5.0, 600),
    ("Domain controllers", 6, 300.0, 1200),
    ("Firewalls and proxies", 8, 1500.0, 450),
    ("DNS resolvers", 4, 2000.0, 250),
    ("Cloud audit logs", 1, 150.0, 1500),
    ("Identity provider", 1, 40.0, 1400),
    ("Web apps and WAF", 20, 60.0, 800),
]
hot_days, cold_days, compression = 30, 365, 8
total_eps = total_gb_day = 0
print(f"{'source':34} {'EPS':>8} {'GB/day':>8}")
for name, n, eps, size in sources:
    e = n * eps; gb = e * size * 86400 / 1e9
    total_eps += e; total_gb_day += gb
    print(f"{name:34} {e:8,.0f} {gb:8,.1f}")
print(f"{'total':34} {total_eps:8,.0f} {total_gb_day:8,.1f}")
hot_tb = total_gb_day * hot_days / 1000
cold_tb = total_gb_day * cold_days / compression / 1000
print(f"\nhot tier ({hot_days} days, indexed, ~1.5x for indexes): {hot_tb * 1.5:.1f} TB")
print(f"cold tier ({cold_days} days, compressed {compression}x): {cold_tb:.1f} TB")
dns_share = 4 * 2000 * 250 * 86400 / 1e9 / total_gb_day
fw_share = 8 * 1500 * 450 * 86400 / 1e9 / total_gb_day
print(f"DNS + firewall share of daily volume: {dns_share + fw_share:.0%}")
```

```text
source                                  EPS   GB/day
Windows endpoints (EDR + Sysmon)      6,000    466.6
Linux servers (auditd)                2,000    103.7
Domain controllers                    1,800    186.6
Firewalls and proxies                12,000    466.6
DNS resolvers                         8,000    172.8
Cloud audit logs                        150     19.4
Identity provider                        40      4.8
Web apps and WAF                      1,200     82.9
total                                31,190  1,503.4

hot tier (30 days, indexed, ~1.5x for indexes): 67.7 TB
cold tier (365 days, compressed 8x): 68.6 TB
DNS + firewall share of daily volume: 43%
```

About 1.5 TB a day: endpoints and firewalls are the largest single sources, and DNS plus firewall logs alone make up 43% of the volume while being low-value per event. Options: filter or aggregate at the edge, keep them in cheaper storage and search them only during investigations, or sample less useful fields. Regulations and standards set minimums (PCI DSS requires a year of audit logs with three months immediately available; Russian rules for critical information infrastructure and personal data systems set their own requirements), and investigations need enough history to find when an intrusion began.

## Coverage, not volume

Map detections to MITRE ATT&CK techniques that matter for your threat model (phishing, valid accounts, credential dumping, lateral movement with remote services, ransomware encryption, exfiltration to cloud storage) and check, for each, whether you have the **data source** and a **tested detection**. Purple team exercises and attack simulations (Atomic Red Team, Caldera) validate coverage. A smaller set of reliable, high-value detections beats thousands of noisy rules.

## Protecting the detection system

Attackers try to disable logging, delete logs and blind EDR. Architect defences: logs shipped off-host immediately; write-once storage; separate admin identities for security tooling; alerts when log sources go silent; EDR tamper protection.

## Common mistakes

- **Collecting everything** without use cases, then deleting logs because of cost.
- **No identity or cloud audit logs**, the most valuable sources.
- **Logs stored where attackers can delete them.**
- **Untested detections** that silently stop working.
- **No response playbooks**, so alerts don't lead to action.

## Try it

A company of 1,500 staff has EDR on endpoints and nothing else. With a modest budget, what would you add first and why?

Possible answer: (1) identity logs (IdP and AD sign-ins, privilege changes): most attacks use valid accounts; (2) cloud and SaaS audit logs (email forwarding rules, mass downloads); (3) a central, immutable log store with alerting when sources go silent; (4) DNS logs (cheap to keep in cold storage, valuable for investigations); then a short list of ATT&CK-mapped detections (impossible travel, MFA fatigue, new admin, disabled EDR, mass file encryption) with playbooks, possibly through a managed detection and response service given the budget.

## Summary

- Detection architecture spans telemetry sources (identity, endpoint, network, cloud, apps, SaaS), a pipeline (collect, transport, store, detect, respond, learn) and protection of the system itself.
- Size volume and cost early; tier storage and handle high-volume sources carefully; meet regulatory retention.
- Measure coverage against ATT&CK techniques with tested detections and exercises, not by volume.

## Key terms

- **SIEM:** Security information and event management.
- **EDR / NDR:** Endpoint / network detection and response.
- **SOAR:** Security orchestration, automation and response.
- **EPS:** Events per second.
- **Detection as code:** Managing detection rules in version control with tests.
- **Purple teaming:** Attackers and defenders working together to test detections.
