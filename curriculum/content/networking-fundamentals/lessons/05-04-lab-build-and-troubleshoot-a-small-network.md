---
title: "Lab: build and troubleshoot a small network"
module: 5
position: 4
minutes: 75
objectives:
  - Build a two-subnet network with switches, a router and servers in a simulator
  - Configure addresses, masks, gateways, DNS and a web server, and test them
  - Find and fix typical faults using ping, ipconfig and name lookups
skills: [network-troubleshooting, ip-addressing-subnetting, switching-routing, network-services]
sources:
  - title: "Filius: Introduction (English)"
    url: https://www.lernsoftware-filius.de/downloads/Introduction_Filius.pdf
  - title: "Filius on SourceForge"
    url: https://sourceforge.net/app/filius/
  - title: "Filius on Flathub (Linux)"
    url: https://flathub.org/en/apps/de.lernsoftware_filius.Filius
---

## Why this matters

Reading about networks is one thing; building one and making it work is what employers look for. In this lab you'll build a small company network in a **simulator**, where you can create computers, switches, routers and servers for free, break things without consequences, and see every packet. Everything you configure is the same as on real equipment: addresses, masks, gateways, DNS and services.

## The simulator: Filius

**Filius** is a free network simulator made for teaching by the University of Siegen in Germany. It runs on Windows and Linux (it's a Java application), offers an English interface, and needs no account. It can simulate computers, notebooks, switches, routers and cables, servers for DNS, DHCP, web and email, and a command line with `ping`, `ipconfig` and `host` (a DNS lookup).

Download it from the official Filius website (lernsoftware-filius.de) or its SourceForge page; on Linux it's also available on Flathub. The official English introduction (linked in the sources) shows where every button is.

> [!NOTE]
> Filius has a **design mode** (build and configure) and a **simulation mode** (run programs and send traffic), switched from the toolbar. If something you configured doesn't seem to work, check which mode you're in.

## The network you'll build

```text
 Office LAN 192.168.1.0/24                    Server LAN 192.168.2.0/24

 [PC-1] ---+                                  +--- [Web server] 192.168.2.10
            |                                  |
 [PC-2] ---[Switch-1]---(192.168.1.1)[Router](192.168.2.1)---[Switch-2]
            |                                  |
 [PC-3] ---+                                  +--- [DNS server] 192.168.2.53
```

| Device | IP address | Mask | Gateway | DNS server |
| --- | --- | --- | --- | --- |
| PC-1 | 192.168.1.11 | 255.255.255.0 | 192.168.1.1 | 192.168.2.53 |
| PC-2 | 192.168.1.12 | 255.255.255.0 | 192.168.1.1 | 192.168.2.53 |
| PC-3 | 192.168.1.13 | 255.255.255.0 | 192.168.1.1 | 192.168.2.53 |
| Router, interface 1 | 192.168.1.1 | 255.255.255.0 | | |
| Router, interface 2 | 192.168.2.1 | 255.255.255.0 | | |
| Web server | 192.168.2.10 | 255.255.255.0 | 192.168.2.1 | 192.168.2.53 |
| DNS server | 192.168.2.53 | 255.255.255.0 | 192.168.2.1 | 192.168.2.53 |

## Part 1: build it

1. In design mode, place three computers, two switches, a router (with two interfaces) and two more computers to act as the servers. Connect them with cables as in the diagram.
2. Give every device a clear name and configure the addresses from the table. (Click a device to open its settings.)
3. On the web server computer, install and start the **web server** application; on the DNS server computer, install and start the **DNS server** and add an A record: `www.company.lab` → `192.168.2.10`.
4. On PC-1, install the **command line** and a **web browser**.

## Part 2: test it, bottom up

In simulation mode, on PC-1:

1. `ipconfig`: are the address, mask, gateway and DNS server what you configured?
2. `ping 192.168.1.12`: another PC in the **same** subnet (switch only).
3. `ping 192.168.1.1`: the gateway.
4. `ping 192.168.2.10`: the web server in the **other** subnet (through the router).
5. `host www.company.lab`: the DNS lookup returns `192.168.2.10`.
6. Open the browser at `http://www.company.lab`: the web server's page appears.

While you test, watch the data exchange view Filius offers for a device (right-click it in simulation mode): you can see the ARP, ICMP, DNS and TCP messages you studied, layer by layer.

## Part 3: troubleshoot

Make **one** of these faults at a time, then test from PC-1 as in part 2. For each, write down the **symptom** (which test fails first), the **cause**, and the **fix**:

| # | Fault to introduce |
| --- | --- |
| A | Change PC-1's gateway to `192.168.1.254` |
| B | Change PC-1's mask to `255.255.255.252` |
| C | Change PC-1's DNS server to `192.168.2.99` |
| D | Delete the cable between Switch-2 and the router |
| E | Stop the web server application |
| F | Give PC-2 the same address as PC-1 |

Expected first failing test (check yourself): A, step 4 (the other subnet is unreachable, while the same subnet still works); B, step 2 (with a /30 mask, PC-1's network is only `192.168.1.8`–`192.168.1.11`, so PC-2 at `.12` and even the gateway at `.1` look like other networks, and the gateway itself can't be reached); C, step 5 (IP addresses work, names don't); D, step 4; E, step 6 only; F, unreliable results for both PCs (an address conflict).

## Part 4 (optional): DHCP

Filius can also run a **DHCP server**. Using the Filius introduction, set up DHCP for the office LAN (pool `192.168.1.100`–`192.168.1.150`, gateway `192.168.1.1`, DNS `192.168.2.53`), switch the PCs to automatic configuration, and check with `ipconfig` that they received addresses from the pool.

## Summary

- A simulator lets you build and break networks safely; the configuration is the same as on real devices.
- Hosts in the same subnet talk through the switch; other subnets need the router and a correct gateway.
- Test bottom up: settings, same subnet, gateway, other subnet, names, service.
- Each fault shows a typical symptom: a wrong gateway breaks only remote traffic; a wrong DNS server breaks only names; a stopped service breaks only that service.

## Key terms

- **Network simulator:** Software that imitates network devices so you can build and test networks.
- **Address conflict:** Two devices configured with the same IP address.
- **Symptom:** The first test that fails, which points to the layer of the fault.
