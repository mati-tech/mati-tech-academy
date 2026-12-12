---
title: Design an addressing plan
kind: homework
submit: [link, text]
points: 15
minutes: 90
---

## Task

A company has headquarters and three branches and has been allocated 10.20.0.0/16 and an IPv6 /48 (use 2001:db8:20::/48).

- HQ: staff 400, Wi-Fi 300, voice 150, servers 60, printers 40, management 30.
- Each branch: staff 50, Wi-Fi 40, voice 20, management 10.
- Point-to-point links: HQ to each branch, and two HQ core links. Router loopbacks for every router.

1. Design a hierarchical IPv4 plan (a summarisable block per site) with VLSM inside each, including 30% growth.
2. Design the IPv6 plan with /64 per VLAN, encoding site and VLAN.
3. Write a Python script with the `ipaddress` module that checks your plan has no overlaps and that each subnet fits its site's block, and include its output.
4. Present the plan as a table: site, VLAN ID, name, IPv4 subnet, gateway, IPv6 subnet, DHCP range.

## What to hand in

A link to the script (repository or gist) and a text answer with the tables and the script's output.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct VLSM with growth and alignment | 5 |
| Summarisable, hierarchical design | 3 |
| Sensible IPv6 plan | 3 |
| Working verification script | 4 |
