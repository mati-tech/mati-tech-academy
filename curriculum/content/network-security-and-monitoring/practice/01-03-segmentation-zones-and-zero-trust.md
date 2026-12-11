---
title: Design a segmented network
kind: homework
submit: text
points: 15
minutes: 60
---

## Task

A small accounting firm has 25 staff laptops, 2 admins, a file server, an accounting application server with its database, a web server hosting the public website, network printers, CCTV cameras, and Wi-Fi for visitors. Staff work from home two days a week.

1. Define the zones (name, purpose, example subnet, which devices).
2. Write the rule matrix between zones and to and from the internet: source zone, destination zone, service/port, allow or deny, and a one-line reason. Use default deny.
3. Explain how staff working from home reach what they need, and how admins reach the management interfaces.
4. Name two zero-trust improvements the firm could add next, and why.

## What to hand in

Your zones table, rule matrix and answers, as text (a simple diagram is welcome).

## How it's graded

| Criterion | Points |
| --- | --- |
| Sensible zones, including DMZ, guest, IoT and management | 4 |
| Rule matrix is default-deny, least-privilege and justified | 6 |
| Secure remote and admin access described | 3 |
| Two relevant zero-trust improvements | 2 |
