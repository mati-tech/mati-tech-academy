---
title: Encapsulation
module: 2
position: 2
minutes: 20
objectives:
  - Explain encapsulation and de-encapsulation
  - Name the data unit at each layer (segment, packet, frame, bits)
  - Say which addresses are added at which layer
skills: [network-models]
sources:
  - title: "Wikipedia: Encapsulation (networking)"
    url: https://en.wikipedia.org/wiki/Encapsulation_(networking)
  - title: "RFC 1122: Requirements for Internet Hosts, Communication Layers"
    url: https://www.rfc-editor.org/rfc/rfc1122
---

## Why this matters

When you open a packet capture in Wireshark (module 5), each packet shows Ethernet, then IP, then TCP, then HTTP, nested inside each other. That nesting is **encapsulation**. Understanding it explains why a packet has several addresses, why routers change some parts of a packet but not others, and how to read a capture.

## Wrapping data, layer by layer

As data goes **down** the layers on the sending computer, each layer adds its own **header** (and the data link layer also adds a **trailer**) with the information it needs. Each layer treats everything it receives from above as its **payload** and doesn't look inside it. This wrapping is **encapsulation**.

| Layer | Adds | Data unit is called |
| --- | --- | --- |
| Application | The application's own data (an HTTP request, a DNS question) | Data |
| Transport | TCP or UDP header: **source and destination ports** | **Segment** (TCP) or datagram (UDP) |
| Network | IP header: **source and destination IP addresses** | **Packet** |
| Data link | Ethernet or Wi-Fi header: **source and destination MAC addresses**, plus a trailer with an error check | **Frame** |
| Physical | Turns the frame into signals | **Bits** |

Picture envelopes inside envelopes:

```text
[ Ethernet header | [ IP header | [ TCP header | HTTP data ] ] | Ethernet trailer ]
   MAC addresses      IP addresses   ports         GET /index.html
```

## Unwrapping on the other side

On the receiving computer, data goes **up**. Each layer reads and removes its own header, checks it, and passes the payload up: the network card checks the frame and removes the Ethernet header, the IP layer checks the address and removes the IP header, TCP puts segments in order and hands the data to the right program using the port number. This is **de-encapsulation**.

## Along the way: what routers change

Between two computers on different networks, the packet passes through routers:

- Each router **removes the frame** (layer 2), looks at the **destination IP address** (layer 3) to choose the next step, and **builds a new frame** with new MAC addresses for the next link.
- The **IP addresses stay the same** from end to end (except where NAT changes them, module 4).
- The ports and application data aren't touched.

So **MAC addresses are for one hop** (one local link) and **IP addresses are for the whole journey**. That's the most important idea in this lesson.

## Example: a request to a web server

You visit a website from your laptop.

| Header | Source | Destination |
| --- | --- | --- |
| TCP | Port 52344 (picked at random by your laptop) | Port 443 (HTTPS) |
| IP | Your laptop's IP address | The web server's IP address |
| Ethernet / Wi-Fi (first hop) | Your laptop's MAC address | Your **router's** MAC address |

Notice the frame is addressed to your router, not the web server: on your LAN, the router is the next stop. The router then re-frames the packet for its next link, and so on.

## Overhead

Every header takes space. If a frame can carry about 1,500 bytes of payload, the IP and TCP headers use some of it (at least 20 bytes each), which is why network speeds you see for actual data are a bit lower than the link speed.

## Try it

For a DNS question sent from your laptop to a DNS server on the internet, fill in: which transport protocol and destination port are typical (hint: DNS usually uses UDP port 53), which IP addresses are in the IP header, and which MAC address is the destination of the first frame.

Answer: UDP, port 53; your laptop's IP to the DNS server's IP; your router's MAC address.

## Summary

- Encapsulation: each layer adds a header around the data from the layer above.
- Data units: segment (transport), packet (network), frame (data link), bits (physical).
- Ports are in the transport header, IP addresses in the network header, MAC addresses in the frame.
- Routers replace the frame at each hop; IP addresses stay end to end.

## Key terms

- **Encapsulation:** Wrapping data in a header at each layer on the way down.
- **Header:** Control information a layer adds in front of the data.
- **Payload:** The data carried inside a header.
- **Segment / packet / frame:** The data units of the transport, network and data link layers.
- **Hop:** One step between two devices on the path, such as laptop to router.
