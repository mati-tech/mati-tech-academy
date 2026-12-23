---
title: Harden a Windows device
kind: homework
submit: text
points: 15
minutes: 210
---

## Task

Harden a Windows 11 virtual machine and prove it.

1. Record the starting state: encryption, local administrators, SMBv1, firewall profiles, Office macro settings, Credential Guard, ASR rules.
2. Apply a baseline (Microsoft security baseline, CIS Level 1 via policy or a script) plus BitLocker with recovery key escrow and Windows LAPS.
3. Enable at least three ASR rules in audit mode, generate test events (for example a macro document that tries to start a process), review them, then enforce.
4. Run a check (CIS-CAT Lite, a script, or Defender vulnerability management) before and after, and report the differences.
5. List any settings you deliberately didn't apply and why (documented deviations).

## What to hand in

A text answer with before/after evidence (command output or screenshots), ASR event evidence and the deviation list.

## How it's graded

| Criterion | Points |
| --- | --- |
| Baseline, encryption and LAPS applied | 5 |
| ASR audit then enforce | 4 |
| Before/after measurement | 3 |
| Justified deviations | 3 |
