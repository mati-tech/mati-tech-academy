---
title: Digital outputs
module: 2
position: 1
minutes: 25
objectives:
  - Configure pins as outputs and set them HIGH or LOW
  - Wire external LEDs correctly to digital pins
  - Use arrays and loops to control several outputs
  - Respect current limits on pins
skills: [microcontroller-io]
sources:
  - title: "Arduino reference: pinMode()"
    url: https://docs.arduino.cc/language-reference/en/functions/digital-io/pinMode/
  - title: "Arduino reference: digitalWrite()"
    url: https://docs.arduino.cc/language-reference/en/functions/digital-io/digitalWrite/
---

## Why this matters

Switching something on and off is the most basic thing firmware does: status LEDs, relays, buzzers, the enable pin of a motor driver. Done right, it's simple. Done wrong, it damages pins or gives confusing behaviour.

## Output pins

A digital pin configured as an **output** is either **HIGH** (close to the supply voltage, 5 V on the Uno) or **LOW** (close to 0 V):

```cpp
pinMode(9, OUTPUT);
digitalWrite(9, HIGH);   // 5 V on pin 9
digitalWrite(9, LOW);    // 0 V on pin 9
```

The Uno has digital pins 0–13 (pins 0 and 1 are also the serial connection to the computer, so avoid them for now), and the analogue pins A0–A5 can also be used as digital pins.

## Sourcing and sinking

An LED can be wired two ways:

- **Pin → resistor → LED → GND:** HIGH turns it on (the pin **sources** current).
- **5 V → resistor → LED → pin:** LOW turns it on (the pin **sinks** current). Some boards and modules are wired this way, which is called **active-low**.

If an LED does the opposite of what you expect, check which way it's wired.

## Several outputs: a traffic light

Three LEDs (red on pin 10, yellow on 11, green on 12, each with a 220 Ω resistor):

```cpp
const int RED = 10, YELLOW = 11, GREEN = 12;

void setLights(bool r, bool y, bool g) {
  digitalWrite(RED, r ? HIGH : LOW);
  digitalWrite(YELLOW, y ? HIGH : LOW);
  digitalWrite(GREEN, g ? HIGH : LOW);
}

void setup() {
  pinMode(RED, OUTPUT);
  pinMode(YELLOW, OUTPUT);
  pinMode(GREEN, OUTPUT);
}

void loop() {
  setLights(true, false, false);  delay(5000);   // red
  setLights(true, true, false);   delay(1500);   // red + yellow
  setLights(false, false, true);  delay(5000);   // green
  setLights(false, true, false);  delay(2000);   // yellow
}
```

(This uses `delay()`, which blocks the processor. Lesson 3.3 shows how to time things without blocking, and lesson 4.2 turns this into a proper state machine.)

With many pins, use an array:

```cpp
const int LEDS[] = {2, 3, 4, 5, 6, 7};
const int N = sizeof(LEDS) / sizeof(LEDS[0]);

void setup() {
  for (int i = 0; i < N; i++) pinMode(LEDS[i], OUTPUT);
}

void loop() {                               // "running light"
  for (int i = 0; i < N; i++) {
    digitalWrite(LEDS[i], HIGH);
    delay(100);
    digitalWrite(LEDS[i], LOW);
  }
}
```

## Current budget

Each LED at about 14 mA is fine on its own pin. Six LEDs at once is about 84 mA from the chip, still within limits, but you can't drive dozens this way: use LED driver chips, shift registers (such as the 74HC595), or addressable LED strips with their own power supply.

## Common mistakes

- **Forgetting `pinMode(…, OUTPUT)`**: the pin then only turns on a weak internal pull-up when written HIGH, so the LED glows faintly.
- **Using pins 0 and 1** and breaking uploads or serial output.
- **Driving relays, motors or buzzers that draw a lot of current** directly from a pin.
- **Magic numbers** like `digitalWrite(11, HIGH)` everywhere; name your pins.

## Try it

1. Write `void allOff()` for the traffic light and use it in `setup()`.
2. Make the running light go back and forth ("Knight Rider").

Possible answers: 1. `void allOff() { setLights(false, false, false); }` called after the `pinMode` calls. 2. After the forward loop, add `for (int i = N - 2; i > 0; i--) { … }` with the same body, so the light returns without repeating the end LEDs.

## Summary

- `pinMode(pin, OUTPUT)` then `digitalWrite(pin, HIGH/LOW)`.
- LEDs can be active-high (sourced) or active-low (sunk).
- Use named constants, helper functions and arrays for several outputs.
- Keep an eye on per-pin and total current; use drivers for bigger loads.

## Key terms

- **Digital output:** A pin set to HIGH or LOW by software.
- **Source / sink:** Supplying current from a pin / absorbing current into a pin.
- **Active-low:** Turned on by a LOW signal.
- **Shift register:** A chip that expands a few pins into many outputs.
