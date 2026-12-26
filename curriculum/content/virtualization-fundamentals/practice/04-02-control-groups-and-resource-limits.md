---
title: Isolate and limit workloads
kind: homework
submit: [link, text]
points: 15
minutes: 150
---

## Task

1. On a Linux machine or VM where you have root, use `unshare` to create PID, UTS, mount and network namespaces; show what a process inside can and cannot see.
2. Using cgroups directly, `systemd-run` or `docker run`, limit a process to 200 MiB of memory and 50% of one CPU; demonstrate an OOM kill and CPU throttling with measurements.
3. Run the same small web application in a container and in a VM; compare start time, memory overhead and image size.
4. Explain which isolation you'd choose for running students' untrusted code submissions, and why.

## What to hand in

A link to your scripts and outputs, and a text answer with your comparison and recommendation.

## How it's graded

| Criterion | Points |
| --- | --- |
| Namespaces demonstrated | 3 |
| Limits with OOM and throttling evidence | 5 |
| Container versus VM comparison | 4 |
| Reasoned isolation choice | 3 |
