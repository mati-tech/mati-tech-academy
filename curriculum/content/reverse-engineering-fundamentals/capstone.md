---
title: "Capstone: full analysis of an unknown binary"
kind: capstone
submit: [link, text]
points: 100
minutes: 1800
---

## The brief

Perform a complete reverse-engineering analysis of a binary without source, and write a professional report. Choose one: (a) a crackme or reversing challenge of medium difficulty (crackmes.one, past Flare-On challenges), (b) a training malware sample in a proper isolated lab, or (c) a binary from firmware of a device you own. The binary must be stripped and at least moderately complex (several functions, some data structures, ideally some obfuscation).

## Requirements

**Triage (15 points)**

- Hashes, format, protections, entropy, strings (including decoded), imports and initial hypotheses.

**Static analysis (30 points)**

- Ghidra project with renamed functions, fixed signatures and recovered structures; reconstructed pseudocode for the key logic; identification of library code and algorithms (constants, idioms).

**Dynamic analysis (25 points)**

- GDB and tracing sessions (scripted where possible) that confirm the static findings, including any decrypted data, keys or configuration; handling of anti-analysis if present.

**Outputs (20 points)**

- Depending on the target: a keygen or solution with explanation (a), IOCs, ATT&CK mapping and tested YARA rules (b), or vulnerability findings with a responsible disclosure draft (c).

**Report (10 points)**

- Executive summary, method, findings with evidence, confidence levels, open questions, and a statement of legal and ethical basis for the work.

## What to hand in

A link to the repository with the Ghidra project export, scripts and rules, and the report as text or PDF.

## How it's graded

| Criterion | Points |
| --- | --- |
| Triage | 15 |
| Static analysis | 30 |
| Dynamic analysis | 25 |
| Outputs | 20 |
| Report | 10 |
