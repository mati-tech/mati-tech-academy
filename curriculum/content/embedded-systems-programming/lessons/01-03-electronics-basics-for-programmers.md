---
title: Electronics basics for programmers
module: 1
position: 3
minutes: 30
objectives:
  - Explain voltage, current, resistance and power
  - Use Ohm's law to choose a resistor for an LED
  - Wire circuits on a breadboard correctly
  - Work safely with pins, power supplies and batteries
skills: [microcontroller-io]
sources:
  - title: "SparkFun: Voltage, current, resistance and Ohm's law"
    url: https://learn.sparkfun.com/tutorials/voltage-current-resistance-and-ohms-law
  - title: "SparkFun: How to use a breadboard"
    url: https://learn.sparkfun.com/tutorials/how-to-use-a-breadboard
  - title: "Arduino: Uno R3 technical specifications"
    url: https://docs.arduino.cc/hardware/uno-rev3/
---

## Why this matters

Firmware only works if the circuit is right. A missing resistor burns out an LED or a pin; a motor connected straight to a pin resets the board or kills it. You don't need to be an electrical engineer, but you need a handful of ideas and one formula.

## Four quantities

- **Voltage (V, volts):** electrical "pressure" between two points. A Uno pin is 5 V when HIGH, 0 V when LOW. Voltage is always measured **between** two points; usually the second is **ground (GND)**, 0 V.
- **Current (I, amperes):** how much charge flows per second. LEDs need around 5–20 mA (milliamps).
- **Resistance (R, ohms, Ω):** how strongly something resists current.
- **Power (P, watts):** P = V × I. Parts have power limits; exceeding them makes them hot.

A circuit needs a complete loop: from the supply, through the parts, back to ground.

## Ohm's law

**V = I × R**, so I = V/R and R = V/I.

An LED also has a **forward voltage** (Vf) it "uses up": roughly 1.8–2.2 V for red, about 3 V for blue or white. The resistor takes the rest. To run a red LED at about 15 mA from a 5 V pin:

R = (5 V − 2 V) / 0.015 A = 200 Ω → use the next standard value up, **220 Ω**.

With 220 Ω the current is (5 − 2)/220 ≈ 13.6 mA: bright enough and safe. Resistors between 220 Ω and 1 kΩ all work for indicator LEDs (higher means dimmer).

## Pin limits

An ATmega328P pin can supply or absorb about 20 mA comfortably; its absolute maximum is 40 mA per pin, and there are limits for the whole chip (roughly 200 mA in total). Stay well below the maximums. Anything bigger than an LED (motors, relays, LED strips, speakers) needs a **driver**: a transistor, a driver chip or a ready-made module, often with its own power supply (lesson 3.2).

## The breadboard

A breadboard lets you build circuits without soldering:

- The short rows of 5 holes on each side of the centre gap are connected together.
- The long rails along the edges (marked + and −) are connected along their length, for power and ground. On some boards the rails are split in the middle.
- Chips and modules straddle the centre gap so their two sides aren't shorted.

A typical LED circuit: **pin 9 → 220 Ω resistor → LED long leg (anode) → LED short leg (cathode) → GND**. The LED only works one way round; the flat edge of its rim marks the cathode.

## Safety habits

- Unplug USB before rewiring.
- Never connect 5 V (or a battery) directly to GND: a **short circuit** can damage the board, the USB port or the battery.
- Check which voltage a module expects (5 V or 3.3 V).
- Lithium batteries can catch fire if shorted, punctured or charged incorrectly; use protected cells and proper chargers.
- Mains electricity (230/120 V) is dangerous: never work on it in this course. Use ready-made, certified relay modules or smart plugs if you must switch mains devices, and ask a qualified person.

## Common mistakes

- **No resistor** with an LED.
- **LED backwards.**
- **Forgetting a common ground** between the board and an external power supply or module.
- **Breadboard rails split** in the middle without noticing.

## Try it

1. A green LED has Vf = 2.1 V and you want about 10 mA from a 5 V pin. Which resistor do you calculate, and which standard value do you use?
2. A 3.3 V Pico pin drives a red LED (Vf = 2 V) through a 220 Ω resistor. What's the current?

Possible answers: 1. (5 − 2.1)/0.010 = 290 Ω → 330 Ω (giving about 8.8 mA). 2. (3.3 − 2)/220 ≈ 5.9 mA: dimmer, but fine.

## Summary

- Voltage pushes, current flows, resistance limits; P = V × I.
- Ohm's law V = I × R chooses LED resistors: R = (Vsupply − Vf)/I.
- Pins supply only small currents; use drivers for bigger loads.
- Build on breadboards carefully: complete loops, common ground, no shorts, no mains.

## Key terms

- **Ground (GND):** The 0 V reference point of a circuit.
- **Ohm's law:** V = I × R.
- **Forward voltage:** The voltage an LED or diode needs to conduct.
- **Short circuit:** An unintended low-resistance path, causing large currents.
- **Breadboard:** A board for building circuits without soldering.
