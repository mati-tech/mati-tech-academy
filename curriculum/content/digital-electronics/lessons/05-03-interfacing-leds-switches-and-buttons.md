---
title: Interfacing LEDs, switches and buttons
module: 5
position: 3
minutes: 30
objectives:
  - Use pull-up and pull-down resistors
  - Debounce buttons
  - Drive LEDs and loads safely
skills: [hardware-interfacing-hdl]
sources:
  - title: "SparkFun: Pull-up resistors"
    url: https://learn.sparkfun.com/tutorials/pull-up-resistors/all
  - title: "Jack Ganssle: A guide to debouncing"
    url: https://www.ganssle.com/debouncing.htm
  - title: "Arduino: Debounce example"
    url: https://docs.arduino.cc/built-in-examples/digital/Debounce/
---

## Why this matters

The first real circuits you build connect logic to the physical world: a button to an input pin, an LED or relay to an output. Getting the electrical details right is the difference between a reliable product and one that registers phantom presses or burns out pins.

## Inputs: pull-up and pull-down resistors

A button connected only between an input pin and ground leaves the pin **floating** when not pressed: it picks up noise and reads randomly. Fix it with a resistor:

- **Pull-up** (for example 10 kΩ from the pin to VCC): the pin reads 1 when released; pressing connects it to ground, reading 0. The input is **active low**.
- **Pull-down** (pin to ground): reads 0 when released, 1 when pressed.

Most microcontrollers have **internal pull-ups** (often 20–50 kΩ) you enable in software, such as `pinMode(pin, INPUT_PULLUP)` on Arduino. When the button is pressed, only V/R flows through the pull-up: 3.3 V / 10 kΩ = 0.33 mA.

## Debouncing

Mechanical contacts **bounce**: they open and close many times for a few milliseconds when pressed. A fast circuit sees several presses. Solutions:

- **Hardware**: an RC filter (for example 10 kΩ and 100 nF, time constant 1 ms) followed by a Schmitt-trigger input (74HC14), or an SR latch with a changeover switch.
- **Software or logic**: accept a new state only after the input has been stable for a time, often 5–20 ms.

```python
raw = [0, 0, 1, 0, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]   # 1 sample per ms

def naive_presses(samples):
    return sum(1 for prev, cur in zip(samples, samples[1:]) if prev == 0 and cur == 1)

def debounced(samples, stable_ms=5):
    state, count, out = 0, 0, []
    for s in samples:
        count = count + 1 if s != state else 0      # how long the input has disagreed with state
        if count >= stable_ms:
            state, count = s, 0
        out.append(state)
    return out

clean = debounced(raw)
print("raw      :", "".join(map(str, raw)))
print("debounced:", "".join(map(str, clean)))
print("naive rising edges:", naive_presses(raw), "| debounced rising edges:", naive_presses(clean))
```

```text
raw      : 0010110111111111010000000000
debounced: 0000000000011111111111000000
naive rising edges: 4 | debounced rising edges: 1
```

The raw signal shows four rising edges for one press; after debouncing there's one clean press and release, delayed by 5 ms, which a person never notices.

## Outputs: LEDs and bigger loads

- **LEDs**: always use a series resistor (lesson 1.2). A pin can **source** current (pin → LED → resistor → ground, LED on when the pin is high) or **sink** it (VCC → resistor → LED → pin, LED on when low).
- **Pin limits**: often 8–25 mA per pin and a total limit for the chip. Check the datasheet's absolute maximum ratings.
- **Bigger loads** (motors, relays, LED strips): use a transistor or MOSFET as a switch. A logic-level N-channel MOSFET with its gate on the pin (through about 100 Ω, with 10 kΩ to ground to keep it off at reset) switches amps.
- **Inductive loads** (relays, motors, solenoids): add a **flyback diode** across the coil. Without it, the voltage spike when switching off can destroy the transistor.
- **Isolation**: optocouplers separate logic from noisy or high-voltage circuits.

## Common mistakes

- **Floating inputs** with no pull-up or pull-down.
- **No debouncing**, so one press counts as several.
- **Driving motors or relays directly from a pin.**
- **No flyback diode** on inductive loads.
- **Exceeding total chip current** with many LEDs on at once.

## Try it

A button uses a 10 kΩ pull-up to 5 V. What does the pin read when released and pressed, and how much current flows when pressed? Is a 1 kHz sample rate with a 10-sample stability check enough to debounce a 3 ms bounce?

Possible answer: released 1, pressed 0; I = 5 / 10 000 = 0.5 mA. Yes: 10 samples at 1 kHz is 10 ms of required stability, longer than the 3 ms bounce.

## Summary

- Use pull-up or pull-down resistors (or internal pull-ups) so inputs never float.
- Debounce mechanical switches with an RC filter and Schmitt trigger, or by requiring a stable time.
- Limit LED current, respect pin limits, and switch big or inductive loads with transistors and flyback diodes.

## Key terms

- **Pull-up resistor:** Holds an input high when nothing drives it.
- **Contact bounce:** Rapid opening and closing of a switch when operated.
- **Debouncing:** Filtering bounce to get one clean transition.
- **Schmitt trigger:** An input with hysteresis that cleans slow or noisy edges.
- **Flyback diode:** A diode that absorbs the voltage spike from an inductive load.
- **Source / sink:** An output supplying current / absorbing current.
