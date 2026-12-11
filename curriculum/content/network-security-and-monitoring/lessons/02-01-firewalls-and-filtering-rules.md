---
title: Firewalls and filtering rules
module: 2
position: 1
minutes: 25
objectives:
  - Compare stateless, stateful and application-layer firewalls
  - Explain how rule order and the default policy work
  - Write a minimal inbound and outbound policy for a server
  - Document and review firewall rules
skills: [firewall-configuration]
sources:
  - title: "NIST SP 800-41 Rev. 1: Guidelines on Firewalls and Firewall Policy"
    url: https://csrc.nist.gov/pubs/sp/800/41/r1/final
  - title: "CIS Critical Security Controls"
    url: https://www.cisecurity.org/controls
---

## Why this matters

A firewall decides which traffic may pass. Done well, it shrinks what an attacker can reach to a few well-protected services. Done badly ("allow any" to get something working), it gives a false sense of safety. Understanding how firewalls make decisions lets you write rules that are both secure and correct.

## Types of firewall

- **Stateless packet filter:** judges each packet alone by addresses, ports and protocol. Fast, but it must explicitly allow reply traffic too, which is error-prone.
- **Stateful firewall:** tracks connections. When an allowed connection starts, replies belonging to it are allowed automatically ("established, related"). This is the normal choice today for both hosts and networks.
- **Application-layer / next-generation firewall (NGFW):** also looks at the application (HTTP, DNS, TLS details), users and known-bad destinations; may include intrusion prevention. A **web application firewall (WAF)** specialises in protecting web apps.

Where they run: **network firewalls** between zones and at the internet edge; **host firewalls** on each server and laptop (lesson 2.2); **cloud security groups** around virtual machines.

## How rules are evaluated

Most firewalls check rules **top to bottom**, and the **first match wins**. If no rule matches, the **default policy** applies. So:

```text
1. allow tcp from any to 10.10.70.10 port 443
2. deny  tcp from any to 10.10.70.10 port 443 from 198.51.100.0/24
default: deny
```

Rule 2 never matters: rule 1 already matched those packets. Put specific rules (especially denies) above general ones.

Choose **default deny** for inbound traffic and allow only what's needed. For outbound (egress) traffic, many networks start with "allow all", but filtering egress too stops a lot of malware C2 and data theft: for example, servers usually don't need to browse the web, only reach update servers and specific APIs.

## A minimal server policy

A public web server that admins manage from the management zone:

| # | Direction | Source | Destination port | Action | Reason |
| --- | --- | --- | --- | --- | --- |
| 1 | In | any | established/related | allow | Replies to allowed traffic |
| 2 | In | 10.10.99.0/24 | 22/tcp | allow | SSH from management only |
| 3 | In | any | 80, 443/tcp | allow | Website |
| 4 | In | any | ICMP echo, limited | allow | Ping for troubleshooting (optional) |
| 5 | Out | server | 53/udp+tcp to DNS servers, 123/udp NTP, 443/tcp update mirrors | allow | Name resolution, time, updates |
| – | Default | | | deny (and log) | Everything else |

## Rule hygiene

- Every rule has an **owner, a reason and a date** (a comment field or a ticket number).
- **Review regularly** and remove rules nobody can explain. Old "temporary" rules are a classic finding in audits.
- Avoid `any` in source, destination **and** port at the same time.
- **Log** denied traffic (rate-limited) and important allowed traffic; logs show scans and misconfigurations.
- **Test** every change from the outside, not just "the rule is in the list".

## Common mistakes

- **Allow-all rules** above more specific denies.
- **Forgetting the reply path** on stateless filters.
- **No egress filtering** on servers.
- **Locking yourself out:** applying a default-deny policy over SSH without first allowing SSH. Keep console access, or use a timed rollback, when changing a remote firewall.

## Try it

A database server (10.10.20.5) must accept PostgreSQL (5432/tcp) only from the web server (10.10.70.10) and SSH only from the management subnet (10.10.99.0/24). Write the inbound rules and the default policy.

Possible answer: allow established/related; allow tcp from 10.10.70.10 to port 5432; allow tcp from 10.10.99.0/24 to port 22; default deny with logging.

## Summary

- Stateful firewalls track connections and are the normal choice; NGFWs and WAFs add application awareness.
- First match wins; the default policy handles everything else: use default deny.
- Filter egress as well as ingress on servers.
- Document, review, log and test rules.

## Key terms

- **Stateful firewall:** A firewall that tracks connections and allows their replies.
- **Default policy:** The action for traffic no rule matches.
- **Egress filtering:** Controlling outbound traffic.
- **NGFW:** Next-generation firewall with application awareness.
- **WAF:** Web application firewall.
