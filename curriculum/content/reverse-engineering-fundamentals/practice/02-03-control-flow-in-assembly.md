---
title: Reconstruct C from assembly
kind: homework
submit: [link, text]
points: 20
minutes: 240
---

## Task

Ask a classmate (or use the provided practice set from a CTF archive) for three small stripped x86-64 binaries without source, each containing at least one loop and one switch or nested condition. For each main function (and any helper it calls):

1. Find main from the entry point and list its calls.
2. Recover argument registers, return values and stack variables.
3. Draw the control-flow graph and mark loops and conditions.
4. Write C code that you believe is equivalent, compile it with the same flags, and compare outputs on several inputs (and, if possible, the disassembly).

## What to hand in

A link to your reconstructed sources and a text answer with CFGs, annotations and test results.

## How it's graded

| Criterion | Points |
| --- | --- |
| Finding main and calls | 3 |
| Correct calling-convention analysis | 4 |
| CFGs with loops and branches identified | 5 |
| Equivalent reconstructed C, verified | 8 |
