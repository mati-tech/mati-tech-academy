---
title: Voltage, current and resistance
module: 1
position: 2
minutes: 30
objectives:
  - Apply Ohm's law and power calculations
  - Choose a resistor for an LED
  - Read a simple schematic
skills: [hardware-interfacing-hdl]
sources:
  - title: "SparkFun: Voltage, current, resistance and Ohm's law"
    url: https://learn.sparkfun.com/tutorials/voltage-current-resistance-and-ohms-law/all
  - title: "All About Circuits: DC textbook, Ohm's law"
    url: https://www.allaboutcircuits.com/textbook/direct-current/chpt-2/voltage-current-resistance-relate/
---

## Why this matters

Digital circuits are still electrical circuits. Burned-out LEDs, damaged microcontroller pins, drained batteries and circuits that "sometimes work" usually come from ignoring basic electrical rules. Three quantities and one law cover most everyday cases.

## The three quantities

| Quantity | Symbol | Unit | Water analogy |
|---|---|---|---|
| Voltage | V | volt (V) | Pressure difference |
| Current | I | ampere (A) | Flow rate |
| Resistance | R | ohm (Ω) | Narrowness of the pipe |

Voltage is always measured **between two points**, usually relative to **ground** (0 V). Current flows around a **closed loop**: from the supply's positive terminal, through the circuit, back to ground.

## Ohm's law and power

**V = I × R**, so I = V / R and R = V / I.

**Power** P = V × I (watts). It becomes heat in a resistor, and parts have maximum ratings: common small resistors are rated 0.25 W.

## Example: an LED resistor

An LED needs a resistor in series to limit current. With a 5 V supply, a red LED with about 2.0 V forward voltage and a target of 10 mA:

R = (V_supply − V_LED) / I = (5 − 2.0) / 0.010 = 300 Ω. Choose the next standard value up, 330 Ω.

```python
E12 = [1.0, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2]   # standard resistor series

def next_standard(r):
    decade = 1
    while True:
        for base in E12:
            if base * decade >= r:
                return base * decade
        decade *= 10

def led_resistor(supply, led_v, current_ma):
    exact = (supply - led_v) / (current_ma / 1000)
    chosen = next_standard(exact)
    actual_ma = (supply - led_v) / chosen * 1000
    power_mw = (actual_ma / 1000) ** 2 * chosen * 1000
    return exact, chosen, actual_ma, power_mw

for supply, led, colour in [(5, 2.0, "red"), (3.3, 2.0, "red"), (5, 3.0, "blue")]:
    exact, chosen, ma, mw = led_resistor(supply, led, 10)
    print(f"{supply} V, {colour}: exact {exact:.0f} ohm -> use {chosen:.0f} ohm, {ma:.1f} mA, {mw:.0f} mW")
```

```text
5 V, red: exact 300 ohm -> use 330 ohm, 9.1 mA, 27 mW
3.3 V, red: exact 130 ohm -> use 150 ohm, 8.7 mA, 11 mW
5 V, blue: exact 200 ohm -> use 220 ohm, 9.1 mA, 18 mW
```

All are far below 0.25 W, so tiny resistors are fine. Picking the next value **up** keeps current at or below the target.

## Series and parallel

- **Series** resistors add: R = R1 + R2. The same current flows through each.
- **Parallel** resistors: 1/R = 1/R1 + 1/R2. The same voltage is across each.
- A **voltage divider** (two resistors in series) gives V_out = V_in × R2 / (R1 + R2). It's used to scale a 5 V signal for a 3.3 V input, or to read a sensor such as a thermistor.

## Reading a schematic

A schematic shows connections, not physical layout. Common symbols: a battery or supply (labelled VCC or 3V3), ground (stacked lines or a triangle), a resistor (zigzag or rectangle), an LED (triangle with a bar and arrows), and a switch. Lines that cross without a dot are **not** connected; a dot means a junction.

## Common mistakes

- **LED without a resistor**, which burns the LED or the pin.
- **Exceeding a microcontroller pin's current**: often 20 mA or less per pin, with a total limit for the chip.
- **Forgetting a common ground** between two boards.
- **Measuring current with the meter in parallel**: ammeters go in series, voltmeters in parallel.

## Try it

A 3.3 V microcontroller pin drives a green LED (forward voltage 2.2 V) at 5 mA. What resistor do you need?

Possible answer: (3.3 − 2.2) / 0.005 = 220 Ω, which is already a standard value.

## Summary

- V = I × R and P = V × I cover most everyday calculations.
- LEDs need series resistors; choose the next standard value up.
- Respect pin current limits, use a common ground and read schematics as connections.

## Key terms

- **Voltage:** Electrical potential difference between two points.
- **Current:** Flow of charge, measured in amperes.
- **Resistance:** Opposition to current, measured in ohms.
- **Ohm's law:** V = I × R.
- **Ground:** The 0 V reference point of a circuit.
- **Voltage divider:** Two series resistors that produce a fraction of a voltage.
