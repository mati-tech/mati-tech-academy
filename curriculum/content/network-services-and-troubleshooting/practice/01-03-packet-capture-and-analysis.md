---
title: Capture and explain three failures
kind: homework
submit: text
points: 15
minutes: 180
---

## Task

In a lab (two VMs or a VM and your own machine), capture and explain three situations with tcpdump or Wireshark.

1. A successful HTTPS connection: identify the TCP handshake, the TLS ClientHello (with SNI), the server's certificate and measure the RTT.
2. A connection to a closed port (RST) and a connection blocked by a firewall rule that drops packets (SYN retries). Show the difference.
3. A transfer with artificial loss or delay (`tc qdisc add dev eth0 root netem loss 2% delay 50ms`): find retransmissions and duplicate ACKs and compare throughput with and without loss.
4. For each case, write the display filters you used and a two-sentence explanation a colleague could understand.

## What to hand in

A text answer with screenshots or tcpdump excerpts, filters and explanations (remove any sensitive data).

## How it's graded

| Criterion | Points |
| --- | --- |
| Handshake, TLS and RTT correctly identified | 4 |
| Refused vs dropped explained with evidence | 4 |
| Loss analysis with throughput comparison | 4 |
| Clear filters and explanations | 3 |
