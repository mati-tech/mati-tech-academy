---
title: Design a battery-powered sensor node
kind: homework
submit: text
points: 15
minutes: 180
---

## Task

Choose a real use case (a soil moisture sensor, a door sensor, a cold-room thermometer, a parking sensor) and design the node on paper.

1. List the sensors you'd use with their accuracy, range and interface (from real datasheets), and explain how you'd calibrate them.
2. Pick a microcontroller and radio, and find their sleep, active and transmit currents in datasheets.
3. Build an energy budget (spreadsheet or Python): duty cycle, average current, and battery life for at least two battery options, including self-discharge and temperature derating.
4. Change one parameter at a time (report interval, sleep current, payload size) and show how battery life changes; identify the dominant factor.
5. Recommend a design that meets a 5-year battery target, or explain why it can't.

## What to hand in

A text answer with the design, the budget (table or code with outputs) and the recommendation.

## How it's graded

| Criterion | Points |
| --- | --- |
| Realistic sensor choice and calibration plan | 3 |
| Correct energy budget from datasheet values | 5 |
| Sensitivity analysis | 4 |
| Justified recommendation | 3 |
