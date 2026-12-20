---
title: Build a 4-bit adder–subtractor
kind: homework
submit: [link, text]
points: 15
minutes: 120
---

## Task

In a logic simulator, build a 4-bit adder–subtractor from full adders you construct from gates:

1. Build a full adder from XOR, AND and OR gates and test it with all eight input combinations.
2. Chain four into a ripple-carry adder.
3. Add a SUB control input that inverts B through XOR gates and feeds carry in, so the circuit computes A + B or A − B.
4. Add carry (C) and signed overflow (V) outputs and a zero flag (Z).
5. Test at least eight cases, including overflow and negative results.

## What to hand in

A link to the simulator file and a text answer with your test table (inputs, outputs and flags) and an explanation of how SUB works.

## How it's graded

| Criterion | Points |
| --- | --- |
| Working full adder | 3 |
| Correct 4-bit addition | 4 |
| Correct subtraction with SUB | 4 |
| Correct C, V and Z flags with tests | 4 |
