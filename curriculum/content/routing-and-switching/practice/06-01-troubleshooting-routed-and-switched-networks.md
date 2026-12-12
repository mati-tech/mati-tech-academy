---
title: Troubleshooting challenge
kind: homework
submit: text
points: 20
minutes: 150
---

## Task

Take a working lab from earlier practice tasks (or build a small network with two switches, two routers and OSPF). Ask a friend to introduce faults, or introduce them yourself and wait a day before fixing them. Include at least five from different layers, for example:

- A wrong access VLAN, a VLAN removed from a trunk, a native VLAN mismatch
- An err-disabled port, an STP root moved to an access switch
- An OSPF MTU or area mismatch, a missing passive interface
- A missing return route, an ACL blocking traffic, wrong NAT inside/outside

For each fault:

1. Describe the symptom as a user would report it.
2. Record your method (bottom up, divide and conquer, follow the path) and the commands you used.
3. Identify the root cause and fix it, one change at a time.
4. Verify and note how monitoring or prevention could have caught it.

## What to hand in

A text answer with a troubleshooting log for each fault.

## How it's graded

| Criterion | Points |
| --- | --- |
| Five faults across different layers | 4 |
| Logical method and correct commands | 6 |
| Correct root causes and fixes | 6 |
| Prevention and monitoring ideas | 4 |
