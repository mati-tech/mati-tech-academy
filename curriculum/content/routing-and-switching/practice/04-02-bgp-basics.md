---
title: Dual-homed BGP edge
kind: homework
submit: [link, text]
points: 20
minutes: 180
---

## Task

Use containerlab with FRRouting. Use private ASNs and documentation prefixes.

1. Build an enterprise edge router (AS 65010, prefix 198.51.100.0/24) connected to two "ISP" routers (AS 64500 and 64501), which both connect to an "internet" router advertising a few prefixes.
2. Configure eBGP with prefix-list filters: advertise only 198.51.100.0/24 outbound; accept only a default route (or a limited set) inbound; set maximum-prefix.
3. Make ISP-A primary for outbound traffic using LOCAL_PREF and for inbound traffic using AS-path prepending towards ISP-B.
4. Verify with `show bgp summary`, the BGP table and traceroutes in both directions; then shut ISP-A's link and confirm failover.
5. Explain what would happen if you removed your outbound filter, and demonstrate it safely in the lab.

## What to hand in

A link to your containerlab topology and configs and a text answer with outputs, the failover test and your route-leak explanation.

## How it's graded

| Criterion | Points |
| --- | --- |
| Working eBGP sessions with correct filters | 6 |
| Outbound preference via LOCAL_PREF | 3 |
| Inbound preference via prepending | 3 |
| Verified failover | 4 |
| Route-leak demonstration and explanation | 4 |
