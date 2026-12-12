---
title: Addressing plans and VLSM
module: 1
position: 3
minutes: 30
objectives:
  - Plan IPv4 subnets with VLSM
  - Document an addressing plan
  - Verify plans with Python's ipaddress module
skills: [switching-routing, network-device-operations]
sources:
  - title: "Python docs: ipaddress"
    url: https://docs.python.org/3/library/ipaddress.html
  - title: "RFC 1918: Address Allocation for Private Internets"
    url: https://www.rfc-editor.org/rfc/rfc1918
  - title: "RFC 4632: Classless Inter-domain Routing (CIDR)"
    url: https://www.rfc-editor.org/rfc/rfc4632
---

## Why this matters

A good addressing plan makes routing tables short, ACLs simple and troubleshooting obvious ("10.2.x.x is building 2"). A bad one leads to overlapping subnets, wasted space and renumbering projects years later. Networking Fundamentals taught subnetting; here you'll plan a whole network.

## Private address space

RFC 1918 ranges: **10.0.0.0/8**, **172.16.0.0/12**, **192.168.0.0/16**. Large organisations use 10.0.0.0/8 for room to grow. Avoid 192.168.0.0/24 and 192.168.1.0/24 for corporate networks: they clash with home networks when staff use a VPN.

## VLSM

**Variable-length subnet masking** gives each subnet only the size it needs. Method:

1. List subnets with the number of hosts each needs (plus growth, typically 25–50%).
2. Sort from largest to smallest.
3. Allocate each from the next free address, aligned to its size.
4. Point-to-point router links get **/30** (2 hosts) or **/31** (RFC 3021, used widely now).
5. Loopbacks for routers get **/32**.

## A hierarchical plan

Make the address encode location and function, so routes **summarise**:

```text
10.<site>.<function/VLAN>.0/24
10.1.0.0/16   Headquarters      10.1.10.0/24  staff     10.1.20.0/24 voice
10.2.0.0/16   Branch A          10.2.10.0/24  staff     ...
10.255.0.0/24 Point-to-point links and loopbacks
```

Headquarters can then advertise a single 10.1.0.0/16 to the rest of the network.

## Checking a plan with Python

The `ipaddress` module does subnet maths reliably. This allocates a /22 for a branch with VLSM:

```python
import ipaddress

block = ipaddress.ip_network("10.2.0.0/22")
needs = {"Staff": 200, "Wi-Fi guests": 100, "Voice": 50, "Printers": 20, "Management": 10, "WAN link": 2}

def prefix_for(hosts):
    for p in range(30, 0, -1):
        if 2 ** (32 - p) - 2 >= hosts:
            return p

free = block.network_address
plan = []
for name, hosts in sorted(needs.items(), key=lambda kv: -kv[1]):
    net = ipaddress.ip_network(f"{free}/{prefix_for(hosts)}")
    plan.append((name, net))
    free = net.broadcast_address + 1

for name, net in plan:
    hosts = list(net.hosts())
    print(f"{name:13} {str(net):16} gateway {hosts[0]}  usable {net.num_addresses - 2}")
print("Next free address:", free, "| still in block:", free in block)
```

```text
Staff         10.2.0.0/24      gateway 10.2.0.1  usable 254
Wi-Fi guests  10.2.1.0/25      gateway 10.2.1.1  usable 126
Voice         10.2.1.128/26    gateway 10.2.1.129  usable 62
Printers      10.2.1.192/27    gateway 10.2.1.193  usable 30
Management    10.2.1.224/28    gateway 10.2.1.225  usable 14
WAN link      10.2.1.240/30    gateway 10.2.1.241  usable 2
Next free address: 10.2.1.244 | still in block: True
```

Each subnet is aligned (a /24 starts on a multiple of 256, a /25 on a multiple of 128) because we allocated largest first. Convention: the **first usable address is the gateway**.

## Document it

Keep the plan in an **IPAM** tool (NetBox, phpIPAM, Infoblox) or at least a shared spreadsheet: subnet, VLAN ID, name, gateway, DHCP range, location, owner. Reserve ranges in each subnet for static devices (printers, switches) outside the DHCP pool.

## Common mistakes

- **Overlapping subnets** that break routing in confusing ways.
- **Allocating smallest first**, leaving gaps that can't fit larger subnets.
- **No room for growth**: a /24 for exactly 250 hosts today.
- **Random allocation** that can't be summarised.

## Try it

A branch gets 10.3.0.0/23. It needs Staff 120 hosts, Wi-Fi 120, Voice 40, Management 10 and one point-to-point link. Allocate it.

Possible answer: Staff 10.3.0.0/25 (126 usable), Wi-Fi 10.3.0.128/25, Voice 10.3.1.0/26 (62), Management 10.3.1.64/28 (14), link 10.3.1.80/30 (or /31), leaving 10.3.1.84 onwards free for growth.

## Summary

- Use RFC 1918 space with a hierarchical plan (site, function) that summarises well.
- VLSM: allocate largest first, aligned, with growth; /30 or /31 for links, /32 loopbacks.
- Verify with tools such as Python's ipaddress and document in IPAM.

## Key terms

- **VLSM:** Different subnet sizes within one block.
- **Summarisation:** Advertising one route covering many subnets.
- **RFC 1918:** Private IPv4 address ranges.
- **IPAM:** IP address management tool.
- **/31:** Two-address subnet for point-to-point links.
