---
title: "Capstone: secure and monitor a small network"
kind: capstone
submit: [link, text]
points: 100
minutes: 900
---

## The brief

Build a small lab network, secure it, monitor it, attack it yourself (only in your lab), and show that your defences block and detect the attack. You'll produce the kind of documentation a security team hands over: a design, configurations, detection evidence and an incident report. It becomes a strong portfolio project for SOC, network security and junior security engineer roles.

## The lab

Using virtual machines on your own computer (VirtualBox, VMware, Hyper-V, Proxmox or similar), build at least:

- a **firewall/router** VM (Linux with nftables, or pfSense/OPNsense) connecting at least three networks: users, servers, and a DMZ or management network;
- a **server** with at least two services (for example a web server and SSH, or a database);
- a **client** VM in the users network;
- a **monitoring** VM (or the firewall itself) running Suricata and, if resources allow, Zeek, with logs collected centrally (for example rsyslog, Wazuh, Elastic or Security Onion);
- an **attacker** VM (for example Kali Linux) that you use only inside the lab.

Never attack or scan anything outside your own lab.

## Requirements

1. **Design:** a network diagram, zone table and default-deny rule matrix.
2. **Prevention:** firewall rules implementing the matrix (with IPv6 handled or disabled deliberately), hardened SSH with keys, a TLS-protected web service, and at least three hardening steps on the server (with before/after evidence, for example from Lynis).
3. **Visibility:** central logging from the firewall, server and IDS with synchronised time; Suricata with an updated ruleset and at least three custom rules.
4. **Attack and detect:** from the attacker VM, perform at least three activities (for example a port scan, SSH password guessing against a test account, a web request with an attack tool's user agent, DNS lookups for a fake malicious domain). For each: show whether it was **blocked** and how it was **detected** (alert, log lines, flows), or explain the gap you found and how you closed it.
5. **Respond:** write an incident report for one of the activities as if it were real: timeline, scope, containment, evidence (with hashes), lessons learned.
6. **Verify:** an external Nmap scan of each zone compared with the intended rule matrix.

## What to hand in

1. A link to a repository (or shared folder) with configurations (**no private keys or passwords**), the diagram, and screenshots or exports of alerts and logs.
2. A report (as text or a PDF in the repository) of 6–10 pages covering the design, implementation, attack-and-detect results, incident report, verification and a reflection on what you would improve.

## How it's graded

| Criterion | Points |
| --- | --- |
| Network design: zones, diagram, default-deny matrix | 15 |
| Prevention: firewall rules, SSH, TLS, hardening with evidence | 20 |
| Visibility: central logs, time sync, Suricata with custom rules | 20 |
| Attack-and-detect results with honest gap analysis | 20 |
| Incident report quality | 15 |
| Verification scans and reflection | 10 |
