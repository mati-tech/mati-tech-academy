---
title: A reliable button counter
kind: homework
submit: [link, text]
points: 15
minutes: 75
---

## Task

1. Connect a push button to pin 2 using `INPUT_PULLUP` and an LED to pin 13.
2. First, write a version **without** debouncing that counts presses and prints the count over serial. Press the button 20 times on real hardware (or use Wokwi's button bounce option) and record how many presses were counted.
3. Add `millis()`-based debouncing (no `delay()`). Repeat the 20 presses and record the count.
4. Make each press toggle the LED, and make a press held longer than 2 seconds reset the counter to zero (print "reset").
5. In a short paragraph, explain what bouncing is and how your debouncing works.

## What to hand in

Your code for steps 2 and 3–4, the counts you measured, a link or photo, and your explanation.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct wiring with INPUT_PULLUP and active-low logic | 3 |
| Measured counts before and after debouncing | 3 |
| Non-blocking debouncing that counts each press once | 5 |
| Toggle and long-press reset work | 2 |
| Clear explanation | 2 |
