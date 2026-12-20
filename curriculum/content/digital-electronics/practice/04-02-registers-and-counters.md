---
title: Counter and clock divider
kind: homework
submit: [link, text]
points: 15
minutes: 120
---

## Task

In a simulator (or with 74HC chips), build:

1. A synchronous 4-bit binary counter with enable and synchronous reset, using D flip-flops and logic (not a ready-made counter component).
2. A mod-10 counter from it, and chain two to count 00–59 like the seconds of a clock (BCD digits).
3. Show each digit on a seven-segment display (you may use a decoder component).
4. Calculate the counter size and settings needed to produce a 1 Hz tick from a 12 MHz clock.

## What to hand in

A link to the simulator file and a text answer with a short timing diagram or screenshot, the reset/wrap logic and your 1 Hz calculation.

## How it's graded

| Criterion | Points |
| --- | --- |
| Synchronous 4-bit counter with enable and reset | 5 |
| Correct mod-10 and 00–59 chaining | 5 |
| Display working | 2 |
| Clock divider calculation | 3 |
