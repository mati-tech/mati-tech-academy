---
title: Performance problems
module: 5
position: 3
minutes: 35
objectives:
  - Diagnose latency, loss and jitter
  - Find MTU and fragmentation problems
  - Understand TCP throughput limits
skills: [network-troubleshooting]
sources:
  - title: "iperf3 documentation"
    url: https://software.es.net/iperf/
  - title: "RFC 1191: Path MTU Discovery"
    url: https://www.rfc-editor.org/rfc/rfc1191
  - title: "Mathis et al.: The macroscopic behavior of the TCP congestion avoidance algorithm"
    url: https://dl.acm.org/doi/10.1145/263932.264023
---

## Why this matters

"It's slow" is harder than "it's down": everything technically works, but users wait. Performance problems come from the network (latency, loss, congestion, MTU), from servers and applications, or from the way protocols behave over long distances. A 1 Gbit/s link between Moscow and Vladivostok can still move a single file at a fraction of that speed, and understanding why saves you from buying bandwidth that won't help.

## The measures

- **Latency (RTT)**: time for a round trip; set by distance (light in fibre travels about 200 km per millisecond, so Moscow–Novosibirsk, about 2,800 km by road and more by fibre, is at least 30–40 ms RTT), queuing and processing.
- **Jitter**: variation in latency; ruins voice and video calls (aim for under 30 ms).
- **Packet loss**: even 1% hurts TCP throughput badly and makes calls choppy.
- **Bandwidth / throughput**: link capacity vs what you actually achieve.

Tools: `ping` and `mtr` for latency, jitter and loss per hop (loss at an intermediate hop that doesn't continue to the destination is usually just ICMP rate limiting there); **iperf3** for throughput between two hosts (`iperf3 -s` on one, `iperf3 -c host -P 4 -t 30` on the other); interface counters for errors and drops; packet captures for retransmissions (lesson 1.3).

## TCP throughput limits

A single TCP connection can't have more data in flight than its window, so throughput ≤ window / RTT. To fill a link you need a window of at least **bandwidth × delay** (the BDP). And with packet loss, standard TCP (Reno-style congestion control) is limited roughly to MSS / (RTT × √loss) × 1.22 (the Mathis formula):

```python
import math

def max_by_window(window_bytes, rtt_ms):
    return window_bytes * 8 / (rtt_ms / 1000) / 1e6                       # Mbit/s

def mathis(mss=1460, rtt_ms=40, loss=0.001):
    return 1.22 * mss * 8 / ((rtt_ms / 1000) * math.sqrt(loss)) / 1e6     # Mbit/s

link = 1000                                                               # 1 Gbit/s
for place, rtt in [("same data centre", 0.5), ("Moscow - Kazan", 12), ("Moscow - Novosibirsk", 45), ("Moscow - Vladivostok", 120)]:
    bdp = link * 1e6 / 8 * rtt / 1000
    print(f"{place:22} RTT {rtt:5.1f} ms | BDP {bdp / 1e6:6.2f} MB | 64 KB window: {min(link, max_by_window(65535, rtt)):7.1f} Mbit/s"
          f" | 0.1% loss: {min(link, mathis(rtt_ms=rtt, loss=0.001)):7.1f} Mbit/s | 1% loss: {min(link, mathis(rtt_ms=rtt, loss=0.01)):6.1f} Mbit/s")
```

```text
same data centre       RTT   0.5 ms | BDP   0.06 MB | 64 KB window:  1000.0 Mbit/s | 0.1% loss:   901.2 Mbit/s | 1% loss:  285.0 Mbit/s
Moscow - Kazan         RTT  12.0 ms | BDP   1.50 MB | 64 KB window:    43.7 Mbit/s | 0.1% loss:    37.6 Mbit/s | 1% loss:   11.9 Mbit/s
Moscow - Novosibirsk   RTT  45.0 ms | BDP   5.62 MB | 64 KB window:    11.7 Mbit/s | 0.1% loss:    10.0 Mbit/s | 1% loss:    3.2 Mbit/s
Moscow - Vladivostok   RTT 120.0 ms | BDP  15.00 MB | 64 KB window:     4.4 Mbit/s | 0.1% loss:     3.8 Mbit/s | 1% loss:    1.2 Mbit/s
```

Over long distances, a small window or a little loss caps throughput far below the link speed. Modern systems scale windows automatically (window scaling, auto-tuning), and newer congestion control like **BBR** copes better with loss, but old devices, middleboxes stripping options, or applications using small buffers still hit these limits. Fixes: reduce loss (find the faulty link or congested queue), use parallel streams, tune buffers, move data closer (caches, replicas), or use WAN optimisation.

## MTU and fragmentation

Each link has an **MTU** (1500 bytes on Ethernet; less inside tunnels, PPPoE, some cloud networks). **Path MTU discovery** relies on routers sending ICMP "fragmentation needed / packet too big" messages; when firewalls block that ICMP, large packets vanish silently (a **PMTUD black hole**): connections open, small pages work, big downloads or certain sites hang.

Test the largest packet that passes without fragmentation:

```bash
ping -M do -s 1472 server.example.ru     # Linux: 1472 + 28 bytes of headers = 1500
ping -f -l 1472 server.example.ru        # Windows
tracepath server.example.ru              # reports the path MTU
```

Reduce the size until it passes; the result plus 28 is the path MTU. Fix by allowing ICMP type 3 code 4 (and ICMPv6 "packet too big", essential for IPv6), clamping TCP MSS on tunnels (lesson 4.2), or setting the correct MTU on interfaces.

## Other causes

- **Duplex mismatch** or bad cables: errors and late collisions on interface counters; renegotiate, replace.
- **Wi-Fi**: interference, weak signal, too many clients per access point, 2.4 GHz congestion; check signal strength and channel utilisation.
- **Congestion and bufferbloat**: links saturated at peak hours, huge queues adding hundreds of milliseconds; QoS for voice, more capacity, or smart queue management (fq_codel).
- **DNS slowness** (lesson 2.2) adding seconds before connections.
- **Server or application**: high time to first byte with fast connect times (lesson 1.2) points away from the network.

## Common mistakes

- **Buying bandwidth** when the problem is latency, loss or window size.
- **Blocking all ICMP**, creating PMTUD black holes.
- **Trusting mtr loss** at intermediate hops that don't affect the destination.
- **Testing throughput with one short transfer** (use iperf3 with time and parallel streams).
- **Blaming the network** without checking server-side timings.

## Try it

Backups from the Vladivostok branch to Moscow (RTT 120 ms) run at about 40 Mbit/s over a 500 Mbit/s link, and `mtr` shows 0.2% loss on the WAN hop. What's going on and what would you try?

Possible answer: a single TCP stream over 120 ms RTT with 0.2% loss is limited by congestion control to a few tens of Mbit/s (the Mathis estimate for classic Reno is under 3 Mbit/s; modern CUBIC and parallel streams explain the 40 Mbit/s you see, but loss still caps throughput far below 500 Mbit/s), so the link capacity isn't the bottleneck. Investigate and fix the loss on the WAN hop (errors, congestion, provider issue); use multiple parallel streams in the backup tool, larger TCP buffers, BBR congestion control on the sender, or deduplicated/incremental backups to send less data.

## Summary

- Measure latency, jitter, loss and throughput with ping, mtr, iperf3, counters and captures; remember the speed-of-light floor on RTT.
- Single TCP flows are limited by window/RTT and by loss (Mathis); long distances make small windows and small loss rates expensive.
- PMTUD black holes from blocked ICMP break large transfers; test with don't-fragment pings and fix ICMP, MSS and MTU; also check duplex, Wi-Fi, congestion, DNS and the server itself.

## Key terms

- **RTT:** Round-trip time.
- **Jitter:** Variation in latency.
- **BDP:** Bandwidth-delay product, data needed in flight to fill a link.
- **TCP window:** How much unacknowledged data a sender may have in flight.
- **Path MTU discovery:** Finding the largest packet size along a path.
- **Bufferbloat:** Excess latency from oversized queues.
