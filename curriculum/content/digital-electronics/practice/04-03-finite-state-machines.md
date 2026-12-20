---
title: Traffic light controller FSM
kind: homework
submit: [link, text]
points: 20
minutes: 180
---

## Task

Design a controller for a crossing between a main road and a side road with a pedestrian button:

- The main road stays green until a car is detected on the side road or a pedestrian presses the button, and has been green for at least 20 seconds.
- Each green is followed by 3 seconds of yellow before the other road gets green.
- The side road green lasts 10 seconds; pedestrians cross while the side road is green.

1. List inputs (sensors, button, timer done) and outputs (lights, timer start).
2. Draw the state diagram and write the transition table.
3. Choose a state encoding and justify it.
4. Implement it in a simulator, in Verilog, or as a Python model with a tick-by-tick test that covers every transition.

## What to hand in

A link to your implementation and a text answer with the diagram, table, encoding choice and test results.

## How it's graded

| Criterion | Points |
| --- | --- |
| Complete, correct state diagram | 6 |
| Transition table and encoding | 4 |
| Working implementation | 6 |
| Tests covering all transitions | 4 |
