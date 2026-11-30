---
title: The OSI and TCP/IP models
module: 2
position: 1
minutes: 25
objectives:
  - Name the seven layers of the OSI model and the four layers of the TCP/IP model
  - Place common protocols and devices in the right layer
  - Use the layers to describe and troubleshoot network problems
skills: [network-models]
sources:
  - title: "Cloudflare Learning Center: What is the OSI model?"
    url: https://www.cloudflare.com/learning/ddos/glossary/open-systems-interconnection-model-osi/
  - title: "RFC 1122: Requirements for Internet Hosts, Communication Layers"
    url: https://www.rfc-editor.org/rfc/rfc1122
---

## Why this matters

Networking involves dozens of protocols. **Layer models** organise them: each layer does one job and relies on the layer below. Network engineers constantly say things like "it's a layer 1 problem" (a cable) or "the switch works at layer 2". The models also give you a troubleshooting order: check from the bottom up.

## The idea of layers

Sending a letter involves layers too: you write the content, put it in an envelope with an address, the post office sorts it, and a van physically carries it. You don't need to know how the van works to write a letter, and the driver doesn't read it. Network layers work the same way: each layer adds what it needs and passes the result down; on the receiving side, each layer reads its part and passes the rest up.

## The OSI model: seven layers

The **OSI** (Open Systems Interconnection) model is the reference model used for teaching and talking about networks.

| # | Layer | Job | Examples |
| --- | --- | --- | --- |
| 7 | **Application** | The network services programs use | HTTP, DNS, SMTP (email), SSH |
| 6 | **Presentation** | Data formats, encryption, compression | TLS encryption, character encodings, JPEG |
| 5 | **Session** | Opening, managing and closing conversations | Session set-up and resumption |
| 4 | **Transport** | Delivery between programs, using **ports**; reliability | TCP, UDP |
| 3 | **Network** | Addressing and **routing** between networks | IP (IPv4, IPv6), ICMP; **routers** |
| 2 | **Data link** | Delivery within one local network, using **MAC addresses** | Ethernet, Wi-Fi; **switches** |
| 1 | **Physical** | Bits as electrical, light or radio signals | Cables, connectors, fibre, radio; hubs |

A memory aid, from layer 1 up: "**P**lease **D**o **N**ot **T**hrow **S**ausage **P**izza **A**way".

## The TCP/IP model: four layers

The internet actually runs on the **TCP/IP** model (also called the internet protocol suite), described in RFC 1122. It merges some OSI layers:

| TCP/IP layer | Corresponds to OSI layers | Protocols |
| --- | --- | --- |
| **Application** | 5, 6, 7 | HTTP, HTTPS, DNS, DHCP, SMTP, SSH |
| **Transport** | 4 | TCP, UDP |
| **Internet** | 3 | IP, ICMP |
| **Link** (network access) | 1, 2 | Ethernet, Wi-Fi |

People use both: TCP/IP describes what is actually implemented, and OSI numbers are the common language. "Layer 2" and "layer 3" always mean the OSI numbers.

## Where devices sit

- **Hubs, cables, repeaters:** layer 1, they only carry signals.
- **Switches:** layer 2, they read **MAC addresses** to forward frames within a LAN.
- **Routers:** layer 3, they read **IP addresses** to forward packets between networks.
- **Firewalls:** layers 3 and 4 (addresses and ports), and often higher.

## Troubleshooting with layers

When something doesn't work, start at the bottom:

| Layer | Question | Check |
| --- | --- | --- |
| 1 Physical | Is it connected? | Cable, link lights, Wi-Fi switched on |
| 2 Data link | Is it on the local network? | Connected to the right Wi-Fi; switch port working |
| 3 Network | Does it have an IP address, and can it reach other networks? | `ipconfig` / `ip addr`, `ping` the router, `ping 8.8.8.8` |
| 4 Transport | Is the service's port reachable? | Firewall rules |
| 7 Application | Does the service itself work? | DNS names resolve, the website responds |

If you can `ping 8.8.8.8` (an IP address on the internet) but `ping google.com` fails, layers 1–3 work and the problem is name resolution (DNS, layer 7). You'll use these tools in module 5.

## Example: loading a web page, layer by layer

| Layer | What happens |
| --- | --- |
| 7 | The browser creates an HTTP request for the page |
| 6 | TLS encrypts it (HTTPS) |
| 4 | TCP delivers it reliably to port 443 on the server |
| 3 | IP addresses it to the server's IP address; routers forward it |
| 2 | Ethernet or Wi-Fi delivers it to the next device using MAC addresses |
| 1 | Bits travel as radio waves, electrical signals or light |

## Try it

Place each item in its OSI layer: a fibre cable, a switch, IP, TCP, HTTP, a router, Wi-Fi, DNS, a hub, TLS.

Answers: 1, 2, 3, 4, 7, 3, 2 (and 1 for the radio), 7, 1, 6.

## Summary

- Layer models split networking into jobs; each layer serves the one above.
- OSI has seven layers: physical, data link, network, transport, session, presentation, application.
- TCP/IP has four: link, internet, transport, application; it's what the internet runs.
- Switches are layer 2 (MAC addresses), routers layer 3 (IP addresses).
- Troubleshoot from the bottom layer up.

## Key terms

- **OSI model:** A seven-layer reference model for network communication.
- **TCP/IP model:** The four-layer model the internet is built on.
- **Layer 2:** The data link layer, where switches forward frames by MAC address.
- **Layer 3:** The network layer, where routers forward packets by IP address.
- **Port:** A number that identifies a program or service on a host, used at the transport layer.
