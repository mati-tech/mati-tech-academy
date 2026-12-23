---
title: Run DHCP and DNS for a small network
kind: homework
submit: [link, text]
points: 15
minutes: 240
---

## Task

Build DHCP and DNS for a lab network with at least two subnets.

1. Configure a DHCP server (Kea, ISC, dnsmasq or Windows) with two scopes, exclusions, one reservation and options for gateway, DNS and NTP; configure a relay for the second subnet.
2. Configure an authoritative DNS zone (BIND, Knot, or Windows DNS) with A, AAAA (if available), CNAME, MX, TXT and PTR records, and a recursive resolver (Unbound or BIND) for clients; set up a secondary or a second resolver.
3. Demonstrate with `dig`: an authoritative answer, a cached answer with a decreasing TTL, NXDOMAIN, and a zone transfer after incrementing the serial.
4. Break three things on purpose (no relay, wrong record, unincremented serial), show the symptoms from a client and how you diagnosed them.

## What to hand in

A repository link with configuration files and a text answer with command outputs and the three fault diagnoses.

## How it's graded

| Criterion | Points |
| --- | --- |
| Working DHCP with relay and options | 4 |
| Working zones, records and resolver | 4 |
| dig demonstrations | 3 |
| Fault diagnoses | 4 |
