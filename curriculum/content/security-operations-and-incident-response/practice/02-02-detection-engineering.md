---
title: Write and test Sigma detections
kind: homework
submit: [link, text]
points: 20
minutes: 240
---

## Task

1. Choose three ATT&CK techniques relevant to a company of your choice (justify with threat intelligence).
2. Write a Sigma rule for each, with ATT&CK tags, severity, false-positive notes and a short triage guide.
3. Generate attack data with Atomic Red Team (in a lab VM) or use a public dataset, and normal data from everyday use.
4. Convert the rules to your SIEM's language (sigma-cli or pySigma), run them, and record true and false positives.
5. Tune at least one rule with a precise exclusion and show the before and after.

## What to hand in

A link to a repository with the rules and test data, and a text answer with results and tuning notes.

## How it's graded

| Criterion | Points |
| --- | --- |
| Justified technique selection | 3 |
| Well-formed Sigma rules with documentation | 6 |
| Tests against attack and normal data | 7 |
| Precise tuning | 4 |
