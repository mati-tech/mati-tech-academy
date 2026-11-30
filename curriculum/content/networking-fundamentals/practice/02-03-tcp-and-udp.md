---
title: Ports and protocols detective
kind: lab
submit: text
points: 10
minutes: 30
---

## Task

1. Open a few websites and a messenger, then open a terminal and list your computer's connections:
   - Windows: `netstat -an`
   - macOS: `netstat -an -p tcp`
   - Linux: `ss -tan`
2. Find three connections in the `ESTABLISHED` state. For each, write the local address and port, the remote address and port, and which service the remote port suggests (use the table in the lesson or the IANA port registry).
3. Explain in your own words why the **local** ports are high random numbers while the **remote** ports are numbers like 443.
4. For each of these applications, say whether TCP or UDP fits better and why: downloading a 2 GB file; an online multiplayer shooter; sending an email; looking up a domain name; watching a live football stream.

## What to hand in

Your table of three connections and your answers.

## How it's graded

| Criterion | Points |
| --- | --- |
| Three connections recorded correctly with services identified | 4 |
| Client and server ports explained | 2 |
| TCP/UDP choices correct and justified | 4 |
