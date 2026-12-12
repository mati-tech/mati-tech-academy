---
title: Analogue input and the ADC
module: 3
position: 1
minutes: 30
objectives:
  - Explain how an analogue-to-digital converter works
  - Read a potentiometer and a light sensor with analogRead()
  - Convert ADC readings to voltages and physical units
  - Reduce noise by averaging
skills: [microcontroller-io]
sources:
  - title: "Arduino reference: analogRead()"
    url: https://docs.arduino.cc/language-reference/en/functions/analog-io/analogRead/
  - title: "Arduino: Analog input pins"
    url: https://docs.arduino.cc/learn/microcontrollers/analog-input/
---

## Why this matters

The physical world isn't just on and off: temperature, light, position, sound and battery voltage vary continuously. Sensors turn them into a voltage, and the microcontroller's **ADC** turns that voltage into a number. Reading it correctly, converting it to real units and dealing with noise are everyday embedded tasks.

## How the ADC works

An **analogue-to-digital converter (ADC)** compares an input voltage with a **reference voltage** and returns a number. The Uno's ADC has:

- **10 bits** of resolution: results from 0 to 1023 (2¹⁰ = 1024 steps);
- a default reference of **5 V** (the supply);
- six inputs, **A0 to A5**.

So each step is about 5 V / 1024 ≈ 4.9 mV, and:

voltage ≈ reading × 5.0 / 1023

(Some references use 1024; the difference is one step and rarely matters.) Never apply more than the supply voltage, or a negative voltage, to an analogue pin.

## A potentiometer

A **potentiometer** is a variable resistor with three legs: the outer ones to 5 V and GND, the middle one (the wiper) to A0. Turning the knob moves the wiper voltage from 0 to 5 V:

```cpp
void setup() {
  Serial.begin(115200);
}

void loop() {
  int raw = analogRead(A0);                // 0..1023
  float volts = raw * 5.0 / 1023.0;
  Serial.print(raw);
  Serial.print("  ");
  Serial.println(volts, 2);                // 2 decimal places
  delay(200);
}
```

Open the Serial Monitor (115200 baud) and turn the knob.

## A light sensor and voltage dividers

A **photoresistor (LDR)** changes resistance with light. Put it in a **voltage divider** with a fixed resistor (for example 10 kΩ):

Vout = Vin × R2 / (R1 + R2)

With the LDR on top (5 V → LDR → A0 → 10 kΩ → GND), more light means lower LDR resistance and a higher voltage at A0. The same divider idea measures a battery higher than 5 V: two resistors scale it down into range (for example 9 V × 10k/(10k+10k) = 4.5 V).

## Converting to units: map and formulas

`map()` rescales integers linearly:

```cpp
int percent = map(analogRead(A0), 0, 1023, 0, 100);
```

For sensors with a formula, use the datasheet. The TMP36 temperature sensor, for example, outputs 0.5 V at 0 °C and 10 mV per °C:

```cpp
float volts = analogRead(A1) * 5.0 / 1023.0;
float celsius = (volts - 0.5) * 100.0;
```

(Digital sensors such as I2C ones avoid conversion and noise issues; lesson 5.2.)

## Noise and averaging

Readings jitter by a few steps. Simple fixes:

- **Average** several readings:

```cpp
int readAveraged(int pin, int samples) {
  long sum = 0;
  for (int i = 0; i < samples; i++) sum += analogRead(pin);
  return sum / samples;
}
```

- **Exponential smoothing** (keeps a running average without storing samples): `smooth = smooth + (raw - smooth) * 0.1;`
- Keep sensor wires short, add a small capacitor (such as 100 nF) from the input to GND, and power sensors from a stable supply.

Note the `long sum`: 64 readings of up to 1023 add up to 65,472, which overflows a 16-bit `int` on AVR (maximum 32,767).

## Common mistakes

- **Integer division**: `raw * 5 / 1023` gives whole volts only. Use `5.0` and `1023.0`.
- **Overflowing `int`** when summing readings.
- **Floating analogue inputs** with nothing connected: they read random values.
- **Over-voltage** on analogue pins.

## Try it

1. What reading do you expect for 2.5 V? For 3.3 V?
2. Using `map()`, make an LED on pin 9 blink faster as the potentiometer turns up (from 1000 ms to 50 ms per half-period).

Possible answers: 1. About 511 and about 675 (3.3 × 1023 / 5). 2. `int period = map(analogRead(A0), 0, 1023, 1000, 50);` then toggle the LED and `delay(period)` (or better, the non-blocking timing from lesson 3.3).

## Summary

- The Uno's 10-bit ADC returns 0–1023 for 0–5 V on A0–A5.
- voltage = reading × 5.0/1023; use datasheet formulas or `map()` for units.
- Voltage dividers turn resistive sensors into voltages and scale down larger voltages.
- Average or smooth to reduce noise; watch integer division and overflow.

## Key terms

- **ADC:** Analogue-to-digital converter.
- **Resolution:** The number of steps an ADC can distinguish (10 bits = 1024).
- **Reference voltage:** The voltage corresponding to the ADC's maximum reading.
- **Voltage divider:** Two resistors that produce a fraction of a voltage.
- **Potentiometer:** An adjustable resistor used as a voltage divider.
