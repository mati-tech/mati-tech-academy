---
title: Transistors and logic families
module: 3
position: 3
minutes: 30
objectives:
  - Explain how MOSFETs act as switches
  - Describe CMOS gates
  - Compare logic levels, fan-out and families like 74HC
skills: [hardware-interfacing-hdl]
sources:
  - title: "All About Circuits: CMOS gate circuitry"
    url: https://www.allaboutcircuits.com/textbook/digital/chpt-3/cmos-gate-circuitry/
  - title: "Texas Instruments: Logic guide"
    url: https://www.ti.com/lit/sg/sdyu001ab/sdyu001ab.pdf
  - title: "SparkFun: Logic levels"
    url: https://learn.sparkfun.com/tutorials/logic-levels/all
---

## Why this matters

Gates are built from transistors, and their electrical behaviour explains real problems: why a 5 V sensor can damage a 3.3 V microcontroller, why chips get hot at high clock speeds, and why a pin can only drive so many inputs.

## The MOSFET as a switch

A **MOSFET** has three terminals: gate, source and drain. The voltage on the gate controls whether current flows between drain and source:

- **nMOS** turns **on** when its gate is high. It's good at pulling an output **down** to ground.
- **pMOS** turns **on** when its gate is low. It's good at pulling an output **up** to VDD.

Almost no current flows into the gate, so a MOSFET acts like a voltage-controlled switch.

## CMOS gates

**CMOS** (complementary MOS) pairs pMOS and nMOS transistors so that, in a steady state, exactly one network conducts:

- **Inverter**: one pMOS from VDD to the output, one nMOS from the output to ground, both gates tied to the input. Input high: nMOS on, output 0. Input low: pMOS on, output 1. Two transistors.
- **NAND**: two pMOS in **parallel** to VDD and two nMOS in **series** to ground. The output is pulled low only when both inputs are high. Four transistors.
- **NOR**: pMOS in series, nMOS in parallel. Four transistors.
- **AND** = NAND + inverter (six transistors), which is why NAND and NOR are the natural CMOS gates.

Because one network is always off, a CMOS gate draws almost no current when idle. Power is used mainly when outputs **switch**, charging and discharging capacitance: dynamic power ≈ C × V² × f. That's why lowering voltage saves so much power and why faster clocks make chips hotter.

## Logic levels and families

| Family | Supply | Notes |
|---|---|---|
| 74LS (TTL) | 5 V | Older bipolar; output high ≥ 2.7 V |
| 74HC (CMOS) | 2–6 V | Common for hobby and education |
| 74HCT | 5 V | CMOS with TTL-compatible inputs |
| 74LVC | 1.65–3.6 V | Low voltage; many parts tolerate 5 V inputs |
| Modern MCUs/FPGAs | 3.3 V, 1.8 V, 1.2 V | Core voltages keep falling |

Key datasheet values: **V_IH** (minimum input voltage read as 1), **V_IL** (maximum read as 0), **V_OH** and **V_OL** (guaranteed output levels). The **noise margin** is V_OH − V_IH (and V_IL − V_OL): how much noise the signal survives.

**Level shifting**: never drive a 3.3 V input with 5 V unless the datasheet says it's **5 V tolerant**. Use a level shifter, a voltage divider (for slow, one-direction signals) or a 74LVC buffer.

## Fan-out, open drain and tri-state

- **Fan-out**: the number of inputs one output can drive while staying within levels and timing. Each input adds capacitance, slowing edges.
- **Open-drain** outputs can only pull low; a **pull-up resistor** provides the high. Several devices can share one wire (wired-AND), which is how **I2C** works.
- **Tri-state** outputs have a third, high-impedance state (Z) so several devices can share a **bus**, with only one driving at a time.

## Common mistakes

- **Connecting 5 V outputs to non-tolerant 3.3 V inputs.**
- **Driving one wire from two push-pull outputs**, which can short them.
- **Leaving CMOS inputs floating**, causing extra current and random values.
- **Forgetting pull-ups** on open-drain lines such as I2C.

## Try it

A 3.3 V microcontroller output gives V_OH = 2.9 V. A 5 V 74HC chip needs V_IH = 3.5 V. Will it work, and what could you use instead?

Possible answer: no, 2.9 V is below 3.5 V, so the input may not read 1. Use a 74HCT part (V_IH = 2.0 V) or a level shifter.

## Summary

- MOSFETs are voltage-controlled switches; CMOS gates pair pMOS pull-ups with nMOS pull-downs.
- CMOS uses power mainly when switching: P ≈ C·V²·f.
- Check V_IH, V_IL, V_OH, V_OL and tolerance when connecting families; use open-drain and tri-state outputs for shared lines.

## Key terms

- **MOSFET:** A transistor controlled by gate voltage.
- **CMOS:** Logic built from complementary pMOS and nMOS transistors.
- **Noise margin:** How much noise a signal can tolerate between output and input levels.
- **Fan-out:** How many inputs an output can drive.
- **Open drain:** An output that can only pull low.
- **Tri-state:** An output with a high-impedance off state.
