---
title: Verilog modules with testbenches
kind: homework
submit: [link, text]
points: 20
minutes: 180
---

## Task

Using EDA Playground, Icarus Verilog or your FPGA vendor's tools:

1. Write a parameterised N-bit up counter with enable and synchronous reset.
2. Write a button debouncer: a two-flip-flop synchroniser followed by a counter that only updates the output after the input has been stable for a configurable number of cycles.
3. Write a seven-segment decoder (4-bit input, 7 outputs) with a `case` statement and a `default`.
4. Write a testbench for each that checks outputs automatically (print PASS/FAIL, not just values) and produces a waveform file.
5. Optional: put them on an FPGA board so a button increments a digit.

## What to hand in

A link to the code (or EDA Playground links) and a text answer with simulation output, a waveform screenshot and any synthesis warnings you fixed.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct counter | 4 |
| Working debouncer with synchroniser | 6 |
| Correct decoder without inferred latches | 4 |
| Self-checking testbenches and waveforms | 6 |
