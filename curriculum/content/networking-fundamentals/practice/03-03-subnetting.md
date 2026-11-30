---
title: Subnetting practice and an office plan
kind: exercise
submit: text
points: 20
minutes: 60
---

## Task

### Part 1: calculations (show your working)

For each address, give the subnet mask, network address, broadcast address, first and last usable host, and the number of usable hosts:

1. `192.168.20.200/27`
2. `172.16.45.10/28`
3. `10.10.130.5/18`
4. `192.168.0.77/29`

### Part 2: plan an office network

A small company has the address range `10.50.0.0/24` and needs:

- Office staff: 60 devices
- Guest Wi-Fi: 40 devices
- Security cameras: 12 devices
- Servers: 5 devices
- A link to a second router: 2 addresses

Using VLSM (largest first), give each group a subnet: network address with prefix, mask, usable range, broadcast address, and the router's address (use the first usable address). Say how many addresses are left unused at the end.

### Part 3: check

Check all your answers with Python's `ipaddress` module and include the code you used.

## What to hand in

Your answers with working, the plan as a table, and your Python check.

## How it's graded

| Criterion | Points |
| --- | --- |
| Part 1: all four calculations correct, with working | 8 |
| Part 2: correct sizes, allocated largest first without overlaps | 8 |
| Part 2: gateway addresses and unused space stated | 2 |
| Part 3: Python check included | 2 |
