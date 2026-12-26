---
title: Storage, networks and templates
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

1. Create a thin-provisioned disk and show its provisioned versus actual size before and after writing data.
2. Build two isolated virtual networks (or VLANs) and a router or firewall VM between them; show which traffic passes and which doesn't.
3. Turn a configured Linux VM into a template (generalise it: remove SSH host keys and machine ID, or use cloud-init) and deploy three clones with different hostnames.
4. Take a snapshot, make a damaging change, revert it, and explain why the snapshot is not a backup.

## What to hand in

A link to your notes with commands and screenshots, and a text answer explaining each step's results.

## How it's graded

| Criterion | Points |
| --- | --- |
| Thin provisioning demonstrated | 3 |
| Isolated networks with tested rules | 4 |
| Correct template and clones | 5 |
| Snapshot experiment and explanation | 3 |
