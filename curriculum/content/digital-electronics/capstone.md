---
title: "Capstone: design and build a digital reaction timer"
kind: capstone
submit: [link, text]
points: 100
minutes: 1800
---

## The brief

Design and build a reaction timer game. After the player presses Start, an LED lights after a random delay of 1–5 seconds; the player presses a button as fast as possible, and the reaction time in milliseconds appears on four seven-segment digits. Pressing too early shows an error code. Build it as a Verilog design for an FPGA board, a Verilog design tested only in simulation, or a fully simulated circuit in Logisim Evolution or Digital. A different system of similar size (a digital combination lock, a stopwatch with lap times, a vending machine controller) is fine if it meets the same requirements.

## Requirements

**Design (25 points)**

- A block diagram: input conditioning, timebase, random delay, control FSM, counters, display driver.
- A state diagram and transition table for the controller, with reset and recovery from unused states.
- Calculations: prescaler values, counter widths, LED and pull-up resistor values for your board or a stated example.

**Implementation (35 points)**

- Synchronised and debounced buttons.
- A 1 ms timebase from the system clock and a BCD counter up to 9999 ms.
- A pseudo-random delay (for example an LFSR).
- Seven-segment decoding and digit multiplexing (or four separate displays in simulation).

**Verification (25 points)**

- Self-checking testbenches (or recorded simulator tests) for the debouncer, counter and FSM, including the too-early case.
- A timing report showing positive slack (FPGA) or an explanation of the critical path and estimated f_max (simulation).

**Report and reflection (15 points)**

- A README with how to build and run it, photos or screenshots, the problems you hit (bounce, metastability, latches) and what you'd improve.

## What to hand in

A link to the repository or simulator files and a text report with diagrams, calculations, test results, timing results and your reflection. A short video of it working is welcome.

## How it's graded

| Criterion | Points |
| --- | --- |
| Design | 25 |
| Implementation | 35 |
| Verification | 25 |
| Report and reflection | 15 |
