---
title: Build a forensic timeline
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

Use a public forensic image or triage collection (for example from a CyberDefenders case or the Digital Corpora collection).

1. Document the evidence: source, SHA-256 hashes and a chain-of-custody record.
2. Parse at least four artefact types (event logs, prefetch or Amcache, registry, `$MFT` or browser history) with tools such as Eric Zimmerman's tools, Plaso or Velociraptor.
3. Build a UTC timeline of the attack's key events.
4. Answer: initial access, what the attacker did, persistence, and what data may have been accessed.

## What to hand in

A link to your timeline (CSV or Timesketch export) and a text answer with the documentation and findings.

## How it's graded

| Criterion | Points |
| --- | --- |
| Evidence documentation and hashes | 3 |
| Correct artefact parsing | 4 |
| Accurate, single-time-zone timeline | 4 |
| Clear answers to the questions | 4 |
