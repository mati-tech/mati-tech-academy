---
title: Capture and explain real traffic
kind: lab
submit: [text, file]
points: 20
minutes: 60
---

## Task

Install Wireshark (wireshark.org) on your own computer and capture your own traffic.

1. Start a capture on your active interface. In a terminal, run `ipconfig /flushdns` (Windows) so the next lookup isn't cached, then `ping -n 2 example.com` (Windows) or `ping -c 2 example.com` (macOS, Linux). Then open any website in a browser. Stop the capture.
2. Use display filters to find and screenshot:
   - **DNS** (`dns`): the question for `example.com` and its answer. Which IP address came back? Which transport protocol and port were used?
   - **ICMP** (`icmp`): an echo request and its reply. What is the TTL in the reply?
   - **ARP** (`arp`): any request and reply. Which IP address was asked for, and which MAC address answered?
   - **TCP handshake** (`tcp.flags.syn == 1`): find a SYN and the matching SYN-ACK to port 443.
3. Click one HTTPS packet and list every layer shown in the middle pane, with the source and destination address (or port) at each layer.
4. Run `traceroute` / `tracert` to a website in another country and explain where the largest jump in round-trip time happens and why it might be there.

## What to hand in

Your screenshots and answers. Before sharing screenshots, make sure they don't show anything private.

## How it's graded

| Criterion | Points |
| --- | --- |
| DNS question and answer found, transport and port named | 4 |
| ICMP request and reply found, TTL read | 3 |
| ARP request and reply explained | 3 |
| TCP handshake identified | 4 |
| Layers of an HTTPS packet listed with their addresses or ports | 4 |
| Traceroute explained | 2 |
