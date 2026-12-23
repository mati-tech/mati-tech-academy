---
title: Triage three binaries
kind: homework
submit: text
points: 15
minutes: 150
---

## Task

Compile three small programs of your own (or use three practice crackmes from crackmes.one, rated easy), stripping at least one and building one statically (`-static`) and one with `-O2`. For each:

1. Record hashes, file type, architecture, PIE/RELRO/NX/canary status.
2. List interesting strings and imports, and say what they suggest.
3. Compare section sizes and symbols between the stripped, static and normal builds.
4. Write two or three hypotheses about behaviour and what you'd check next.

## What to hand in

A text answer with a triage table per binary and your hypotheses.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct identification and protections | 4 |
| Strings and imports interpreted | 4 |
| Build comparison | 4 |
| Sensible hypotheses | 3 |
