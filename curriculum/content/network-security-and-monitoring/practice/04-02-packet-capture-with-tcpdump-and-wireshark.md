---
title: Investigate a packet capture
kind: homework
submit: text
points: 20
minutes: 120
---

## Task

Create a capture in your lab, then analyse it like an analyst.

1. On your lab server, start `sudo tcpdump -i any -nn -w lab.pcap` (or capture with Wireshark on a lab VM).
2. From another lab machine, generate traffic: visit the server's website over HTTP, look up a few domain names, run `nmap -sS -p 1-200` against the server, and make three failed SSH logins.
3. Stop the capture and open it in Wireshark. Using filters and statistics, answer:
   - Which hosts appear, and which conversation transferred the most bytes?
   - Which protocols appear (Protocol Hierarchy)?
   - Which DNS names were queried?
   - Show the HTTP request and response with Follow TCP Stream. What can an eavesdropper see?
   - Find the port scan: give a display filter that isolates it, the scanning host, how many ports were probed and how the open ports answered compared with closed ones.
   - What can you see, and not see, of the SSH login attempts?
4. Write a short "analyst note" (half a page) summarising what happened in the capture, with timestamps and packet numbers as evidence.

## What to hand in

The display filters you used, screenshots or copied results for each question, and your analyst note. Don't submit the pcap if it contains any real personal data.

## How it's graded

| Criterion | Points |
| --- | --- |
| Overview questions answered with statistics | 4 |
| DNS and HTTP analysis correct, including the eavesdropping point | 4 |
| Port scan isolated and explained correctly (SYN-ACK vs RST) | 5 |
| SSH visibility explained (encrypted content, visible metadata) | 3 |
| Clear analyst note with evidence | 4 |
