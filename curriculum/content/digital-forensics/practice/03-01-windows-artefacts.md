---
title: Trace activity on a Windows system
kind: homework
submit: [link, text]
points: 15
minutes: 210
---

## Task

1. In a Windows VM you control, connect a USB stick, browse and open files on it, run a program from Downloads, and log on over RDP once.
2. Collect artefacts with KAPE or by copying hives, event logs, prefetch, LNK files and jump lists from the VM (or a snapshot).
3. Parse them with Eric Zimmerman's tools (Registry Explorer, PECmd, LECmd, JLECmd, EvtxECmd) and find evidence of each action.
4. Build a short table: action, artefacts, timestamps (UTC), and whether the sources agree.

## What to hand in

A link to your parsed output (no personal data), and a text answer with the table and a short explanation.

## How it's graded

| Criterion | Points |
| --- | --- |
| Collection | 3 |
| Correct parsing | 4 |
| Evidence for each action | 5 |
| Corroboration and timestamps | 3 |
