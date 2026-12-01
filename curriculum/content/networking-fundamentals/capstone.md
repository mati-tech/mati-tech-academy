---
title: "Capstone: design, build and document a company network"
kind: capstone
submit: [file, text]
points: 100
minutes: 480
---

## The brief

A small company is moving into a new office and has asked you to design its network. They have the address range `10.20.0.0/24` and an internet connection with one public IPv4 address.

They need:

| Group | Devices |
| --- | --- |
| Staff computers | 50 |
| Guest Wi-Fi | 25 |
| Printers and cameras | 10 |
| Servers (a web server and a DNS server) | 4 |
| Link between the office router and a second router | 2 |

## Your tasks

### 1. Address plan (20 points)

Plan the subnets with VLSM, largest first. For each group give: network address and prefix, mask, usable range, broadcast address and the gateway address. Say how much of the range is left for growth. Check your plan with Python's `ipaddress` module and include the code.

### 2. Design (20 points)

Draw a diagram of the network: router(s), switches, access points, servers and groups of hosts, with every subnet labelled. Explain in a few sentences:

- how staff and guests are kept separate (VLANs or separate switches) and how traffic between them is controlled;
- how the office's private addresses reach the internet (NAT);
- which devices get addresses from DHCP, which get reservations or static addresses, and why;
- where the single points of failure are, and one way to reduce one of them.

### 3. Build and test in Filius (30 points)

Build a simplified version in Filius with at least the staff subnet, the server subnet and the router between them, using addresses from your plan. Configure a DNS server with an A record for the web server, and a web server. Test bottom up from a staff computer (`ipconfig`, ping in the same subnet, the gateway, the other subnet, a name lookup, the web page) and include screenshots of each test.

### 4. Troubleshooting log (20 points)

Introduce three different faults (one at a time), for example a wrong gateway, a wrong mask, a wrong DNS server, a missing cable or a stopped service. For each, document: the symptom (which test failed first), how you found the cause, and the fix.

### 5. Reflection (10 points)

In 5–10 sentences: what would change if the company also used IPv6, and what you'd check first if staff reported "the internet is slow".

## What to hand in

One document (PDF or a shared link) with your plan, diagram, explanations, screenshots and log, plus your saved Filius project file.

## How it's graded

| Section | Points |
| --- | --- |
| 1. Correct VLSM plan with gateways, growth space and Python check | 20 |
| 2. Clear diagram; separation, NAT, addressing and failure points explained | 20 |
| 3. Working Filius network with screenshots of every test | 30 |
| 4. Three faults documented with symptom, cause and fix | 20 |
| 5. Reflection on IPv6 and slow-internet troubleshooting | 10 |
| **Total** | **100** |
