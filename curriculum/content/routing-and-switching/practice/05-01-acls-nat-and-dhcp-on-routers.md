---
title: Branch edge services
kind: homework
submit: text
points: 20
minutes: 120
---

## Task

In a lab, build a branch with a router (or layer 3 switch plus router), VLANs for staff (10), guests (20) and printers (30), and an "ISP" link.

1. Configure DHCP pools for staff and guests with excluded ranges, and static addresses for printers.
2. Configure PAT for internet access, and a static NAT/port forward publishing an internal web server.
3. Write extended ACLs: guests reach only DNS and the internet (not internal networks); only staff can print; management access (SSH) to the router only from VLAN 99.
4. Test each rule with permitted and denied traffic and show ACL hit counts.
5. Explain where you applied each ACL and why.

## What to hand in

A text answer with configurations, test results (including `show ip nat translations` and `show access-lists`) and your explanations.

## How it's graded

| Criterion | Points |
| --- | --- |
| DHCP correctly configured | 3 |
| PAT and static NAT working | 5 |
| ACLs meet the policy | 6 |
| Tests prove permits and denies | 4 |
| Placement explained | 2 |
