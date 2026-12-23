---
title: Debug, trace and patch your own program
kind: homework
submit: [link, text]
points: 20
minutes: 240
---

## Task

Write a small program of your own with a feature-flag or licence check, a configuration file and a network connection attempt to localhost. Strip it, then, as if you had no source:

1. Use strace to describe its behaviour (files, network, exit codes).
2. Use GDB (scripted with `-batch -x`) to confirm the check's logic by reading registers at the decision point.
3. Patch the decision with a same-length change, located by a unique byte pattern in a script, and verify by disassembly and testing.
4. Write an LD_PRELOAD library that changes one library call's behaviour (time, file opening or network) without patching.
5. Explain legal limits: why this is acceptable for your program and when it wouldn't be.

## What to hand in

A link to the code (program, GDB script, patch script, preload library) and a text answer with outputs and explanations.

## How it's graded

| Criterion | Points |
| --- | --- |
| Behavioural summary with strace | 4 |
| Scripted GDB confirmation | 5 |
| Correct, verified patch | 5 |
| LD_PRELOAD interposition | 4 |
| Legal explanation | 2 |
