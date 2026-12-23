---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Troubleshoot an end-to-end scenario
  - Show the course outcomes in a final quiz
skills: [network-troubleshooting, core-network-services, network-service-operations]
sources:
  - title: "Google SRE book: Effective troubleshooting"
    url: https://sre.google/sre-book/effective-troubleshooting/
  - title: "Wireshark User's Guide"
    url: https://www.wireshark.org/docs/wsug_html_chunked/
---

## You've reached the end

You can now run and repair the services networks depend on: trace a request from DHCP and DNS through TCP, TLS and proxies to back ends; troubleshoot layer by layer with ip, ping, mtr, dig, nc, ss, curl and openssl; read packet captures for handshakes, resets and retransmissions; configure and fix DHCP scopes and relays, DNS zones and caches, and NTP hierarchies; run nginx reverse proxies with correct certificates; make email deliverable with SPF, DKIM and DMARC; serve files over SMB and NFS with the right permissions; use SSH safely; build and debug VPNs including MTU issues; balance load with real health checks; monitor with synthetic checks and golden signals; analyse logs; diagnose latency, loss and throughput limits; and document, change and secure services. The final quiz checks the ideas; the capstone asks you to build and break a small network.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Foundations | Map service chains and dependencies, apply a troubleshooting method, read packet captures |
| 2. Core services | Run and fix DHCP, DNS and NTP |
| 3. Application services | Run reverse proxies with TLS, deliver email reliably, share files securely |
| 4. Remote access and resilience | Use SSH and VPNs safely, load balance with health checks and failover |
| 5. Monitoring and performance | Monitor services, analyse logs, diagnose latency, loss, MTU and throughput |
| 6. Practice and operations | Work real incidents, write postmortems, document and change services safely |

## An end-to-end scenario

Before the quiz, think through this: at 10:00 on Monday, staff in the Samara branch report that "nothing works" except the internet. Moscow is fine. A sensible path:

1. **Scope**: one branch, internal services only; internet works, so local link, DHCP and the branch's internet are probably fine.
2. **From a branch PC**: `ipconfig /all` (address, gateway, DNS server: the branch DNS or Moscow?), `nslookup crm.corp.example.ru` (resolves?), `Test-NetConnection crm.corp.example.ru -Port 443` (reachable?).
3. **Suppose names resolve but connections time out**: suspect the site-to-site VPN. Check its status (IKE/ESP SAs, last handshake), the change calendar (firewall firmware updated over the weekend?), and logs on both ends.
4. **Suppose the tunnel is up but only small requests work**: MTU/MSS after the firmware update reset MSS clamping (lesson 4.2); test with don't-fragment pings.
5. **Fix, verify from a branch PC, communicate, write the postmortem** with actions (config backup and review after firmware updates, synthetic checks from the branch).

## Where to go next

- **Courses here:** Routing and Switching, Network Security and Monitoring, Monitoring and Observability, Shell Scripting and Automation, Infrastructure as Code, Cloud Fundamentals.
- **Certifications:** CompTIA Network+, Cisco CCNA, Linux Foundation LFCS, LPIC-2 (network services topics).
- **Practice:** build a lab with VMs: a router, DNS (BIND or Unbound), DHCP (Kea or dnsmasq), chrony, nginx with TLS, Postfix, Samba, WireGuard and Zabbix or Prometheus, then break things deliberately and fix them.

## Key terms

- **Service chain:** The sequence of services a request depends on.
- **Hypothesis:** A specific, testable explanation for a symptom.
- **Path MTU:** The largest packet size that passes a path unfragmented.
- **Health check:** A probe deciding whether a back end gets traffic.
- **Postmortem:** A written review of an incident and its follow-up actions.
