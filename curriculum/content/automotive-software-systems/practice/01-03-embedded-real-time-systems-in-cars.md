---
title: Architecture and real-time control
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

1. For a vehicle function of your choice (for example power windows with anti-pinch, or an electric parking brake), describe its domain, sensors, actuators and where it would run in a distributed and in a zonal architecture.
2. Implement a fixed-point controller in C (PI or PID with saturation and anti-windup) for a simple plant model, compile with `-Wall -Wextra`, and compare with a floating-point version.
3. Show a test where the output saturates and demonstrate the effect of anti-windup with and without it.
4. List five MISRA-style rules your code follows and one it would need a deviation for.

## What to hand in

A link to your code and plots, and a text answer with your architecture description and results.

## How it's graded

| Criterion | Points |
| --- | --- |
| Architecture description | 3 |
| Correct fixed-point controller | 5 |
| Saturation and anti-windup demonstration | 4 |
| Coding-rule discussion | 3 |
