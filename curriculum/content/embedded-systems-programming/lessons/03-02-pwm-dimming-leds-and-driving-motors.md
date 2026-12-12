---
title: "PWM: dimming LEDs and driving motors"
module: 3
position: 2
minutes: 30
objectives:
  - Explain pulse-width modulation and duty cycle
  - Dim an LED and fade it smoothly with analogWrite()
  - Drive a DC motor safely with a transistor or driver
  - Control a servo motor
skills: [microcontroller-io]
sources:
  - title: "Arduino reference: analogWrite()"
    url: https://docs.arduino.cc/language-reference/en/functions/analog-io/analogWrite/
  - title: "Arduino: Basics of PWM"
    url: https://docs.arduino.cc/learn/microcontrollers/analog-output/
  - title: "Arduino: Servo library"
    url: https://docs.arduino.cc/libraries/servo/
---

## Why this matters

Digital pins are only on or off, yet devices dim lights, control motor speed and position servos. The trick is **pulse-width modulation (PWM)**: switching on and off so fast that the average does the work. It's everywhere, from phone screens to electric vehicles.

## Duty cycle

A PWM signal repeats a fixed period. The **duty cycle** is the share of each period spent HIGH:

- 0% → always LOW (off);
- 25% → HIGH a quarter of the time: an LED looks about a quarter as bright;
- 100% → always HIGH.

The average voltage is duty × 5 V. LEDs flicker too fast for eyes to see; motors smooth it out mechanically.

## analogWrite()

On the Uno, PWM is available on pins **3, 5, 6, 9, 10 and 11** (marked with `~`). `analogWrite(pin, value)` takes 0–255:

```cpp
const int LED = 9;

void setup() {
  pinMode(LED, OUTPUT);
}

void loop() {
  for (int b = 0; b <= 255; b++) {     // fade in
    analogWrite(LED, b);
    delay(4);
  }
  for (int b = 255; b >= 0; b--) {     // fade out
    analogWrite(LED, b);
    delay(4);
  }
}
```

The PWM frequency is about 490 Hz on most Uno pins and about 980 Hz on pins 5 and 6. Despite its name, `analogWrite()` produces PWM, not a true analogue voltage.

Combine with the ADC: `analogWrite(LED, analogRead(A0) / 4);` maps 0–1023 to 0–255, so the potentiometer sets brightness. Human eyes perceive brightness non-linearly, so fades look smoother with a **gamma** curve (for example `value = 255 * pow(x, 2.2)` for x from 0 to 1).

## Driving a DC motor

A motor needs far more current than a pin can give (often hundreds of mA, much more at start-up), and when it switches off it produces a voltage spike. Never connect it to a pin. Use:

- **A transistor** (a logic-level N-channel MOSFET, or an NPN transistor with a base resistor) as a switch: pin → gate/base, motor between the motor supply and the transistor, transistor to GND;
- **a flyback diode** across the motor, to absorb the spike;
- **a separate motor supply**, with its GND connected to the Arduino's GND;
- or simply a **motor driver** board (such as one based on the DRV8833, TB6612FNG or L298N), which includes the transistors and protection and can reverse direction with an **H-bridge**.

PWM on the transistor's control pin sets the speed.

## Servos

A hobby **servo** moves to an angle given by a pulse of about 1–2 ms repeated every 20 ms. The Servo library generates it:

```cpp
#include <Servo.h>

Servo arm;

void setup() {
  arm.attach(9);                 // signal wire to pin 9
}

void loop() {
  int angle = map(analogRead(A0), 0, 1023, 0, 180);
  arm.write(angle);              // degrees
  delay(15);
}
```

Power servos from a supply that can deliver their current (they can draw hundreds of mA when moving or stalled), not from the Uno's 5 V pin, and share the ground.

## Common mistakes

- **Using `analogWrite()` on a non-PWM pin**: values below 128 give LOW, others HIGH.
- **Motors directly on pins**, or without a flyback diode.
- **No common ground** between motor supply and board.
- **Servo jitter and resets** from powering servos through the board.

## Try it

1. What duty cycle and average voltage does `analogWrite(9, 64)` give?
2. Make an LED "breathe" (fade in and out) with a full cycle of about 3 seconds.

Possible answers: 1. 64/255 ≈ 25%, about 1.25 V average. 2. 256 steps up and 256 down = 512 steps in 3000 ms, so about 6 ms per step: use `delay(6)` in both loops (or a non-blocking version with `millis()`).

## Summary

- PWM switches quickly; the duty cycle sets the average power.
- `analogWrite(pin, 0–255)` on pins 3, 5, 6, 9, 10, 11 of the Uno.
- Drive motors through transistors or driver boards, with flyback protection, separate supplies and a common ground.
- Servos take position pulses; the Servo library makes them easy.

## Key terms

- **PWM:** Pulse-width modulation: varying the on-time of a fast square wave.
- **Duty cycle:** The percentage of each period that a signal is HIGH.
- **MOSFET:** A transistor commonly used as an electronic switch.
- **Flyback diode:** A diode that absorbs voltage spikes from motors and relays.
- **H-bridge:** A circuit that drives a motor in both directions.
- **Servo:** A motor with built-in position control.
