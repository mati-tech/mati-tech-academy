---
title: Build and test a host firewall
kind: homework
submit: text
points: 20
minutes: 90
---

## Task

Use two lab machines you control: a Linux server VM and a second machine (another VM or your computer) on the same virtual network.

1. On the server, run a web server (for example `sudo apt install nginx`) and note which ports listen with `sudo ss -tulpn`.
2. Write an nftables ruleset (an `inet` table) that:
   - drops incoming traffic by default and allows established/related traffic and loopback,
   - allows SSH only from your second machine's address,
   - allows HTTP and HTTPS from anywhere,
   - rate-limits ICMP echo requests and allows ICMPv6,
   - logs a limited number of dropped packets with a prefix.
3. Check it with `nft -c -f`, load it, and make it persist across reboots.
4. From the second machine, test with `nmap -Pn -p 22,80,443,3306` and with `nc -zv`. Then change your second machine's IP address (or test from a third source) and show that SSH is filtered.
5. Show the logged drops with `journalctl -k`.

## What to hand in

Your ruleset file, the commands, the Nmap results from both sources, a few log lines, and a short explanation of each result.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct default-deny, stateful ruleset covering IPv4 and IPv6 | 7 |
| SSH limited to one source; web open | 4 |
| Syntax check, loading and persistence shown | 3 |
| Tests from allowed and disallowed sources, correctly interpreted | 4 |
| Drop logging demonstrated | 2 |
