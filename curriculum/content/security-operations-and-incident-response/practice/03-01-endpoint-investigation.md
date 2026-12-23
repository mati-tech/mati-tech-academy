---
title: Investigate an infected endpoint
kind: homework
submit: text
points: 15
minutes: 180
---

## Task

Use a public practice case (for example from CyberDefenders, Blue Team Labs Online or LetsDefend) or a lab VM where you run a harmless Atomic Red Team test chain (macro-like parent, PowerShell, scheduled task, network connection).

1. Reconstruct the process tree from Sysmon or EDR data and decode any obfuscated commands.
2. List every persistence mechanism you find and how (Autoruns, event logs, registry).
3. Identify network connections and their purpose.
4. Map each step to ATT&CK.
5. Write a short findings summary with recommended containment and eradication steps.

## What to hand in

A text answer with the process tree, persistence list, network findings, ATT&CK mapping and summary.

## How it's graded

| Criterion | Points |
| --- | --- |
| Accurate process tree and decoding | 4 |
| Complete persistence findings | 4 |
| Network analysis and ATT&CK mapping | 4 |
| Clear summary and recommendations | 3 |
