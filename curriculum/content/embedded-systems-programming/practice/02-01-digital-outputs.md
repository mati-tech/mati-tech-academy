---
title: Traffic light controller
kind: homework
submit: [link, text]
points: 15
minutes: 60
---

## Task

Build a traffic light with three LEDs (red, yellow, green) on an Arduino Uno or in Wokwi.

1. Draw or screenshot the circuit, and calculate the resistor value for each LED (state the forward voltages you assumed and the current you chose).
2. Write a sketch that runs the sequence red (5 s) → red + yellow (1.5 s) → green (5 s) → yellow (2 s), repeating. Use named pin constants and a helper function that sets all three LEDs at once.
3. Add a "night mode": when a constant `NIGHT_MODE` is `true`, only the yellow LED flashes once per second.
4. Explain in 3–4 sentences why this sketch, which uses `delay()`, would be hard to extend with a pedestrian button, and what you will change in later lessons.

## What to hand in

A link to your Wokwi project or a photo/video of the hardware, your code, the resistor calculations, and your explanation.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct, safe circuit with calculated resistors | 4 |
| Correct sequence with named pins and a helper function | 5 |
| Working night mode | 3 |
| Clear explanation of the delay() limitation | 3 |
