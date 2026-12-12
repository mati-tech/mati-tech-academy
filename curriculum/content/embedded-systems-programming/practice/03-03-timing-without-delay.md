---
title: Three tasks at once
kind: homework
submit: [link, text]
points: 20
minutes: 90
---

## Task

Write a sketch with **no `delay()` calls** that runs three tasks at the same time:

1. A status LED on pin 13 that blinks once per second.
2. Every 2 seconds, read a potentiometer on A0, convert it to a voltage, and print `millis()`, the raw value and the voltage on one line over serial.
3. A debounced button on pin 2 that toggles an LED on pin 9; while that LED is on, its brightness (PWM) follows the potentiometer.

Then:

4. Add a fourth task that prints the number of `loop()` passes per second. Report the number you see, and what happens to it if you add a `delay(100)` anywhere.
5. Write a short C program on your PC that demonstrates why `now - last >= interval` is correct across the 32-bit wrap and `now >= last + interval` is not (choose your own example values).

## What to hand in

Your sketch, sample serial output, a link or video, the loop-rate numbers with your explanation, and the PC program with its output.

## How it's graded

| Criterion | Points |
| --- | --- |
| Three tasks run independently without delay() | 8 |
| Correct ADC conversion and PWM control | 4 |
| Loop-rate measurement and explanation | 3 |
| Correct overflow demonstration on the PC | 5 |
