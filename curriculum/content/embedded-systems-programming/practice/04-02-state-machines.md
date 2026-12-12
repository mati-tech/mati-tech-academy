---
title: Pedestrian crossing state machine
kind: homework
submit: [link, text]
points: 20
minutes: 120
---

## Task

Build the pedestrian crossing from lesson 4.2 on a board or in Wokwi: car lights (red, yellow, green), a pedestrian walk light (green) and a button.

1. Draw the state diagram and write the transition table, including what happens to button presses in each state.
2. Implement it in C/C++ as a non-blocking state machine with an `enum`, a `switch`, timeouts measured from state entry, and outputs set in one place per state.
3. Add these requirements:
   - during the last 5 seconds of WALK the walk light flashes (twice per second);
   - after returning to car green, at least 15 seconds must pass before the next crossing, but a press during that time is remembered and served afterwards.
4. Log every transition over serial with the time.
5. Put the state machine logic in functions that don't call Arduino functions, and test them on your PC with at least five test cases (for example: press ignored during WALK, remembered press served after 15 s).

## What to hand in

The diagram and table, the sketch, a sample of the serial log, a link or video, and the PC test file with its output.

## How it's graded

| Criterion | Points |
| --- | --- |
| Complete diagram and transition table | 4 |
| Correct non-blocking FSM implementation | 6 |
| Flashing and minimum-green requirements work | 4 |
| Transition logging | 1 |
| PC tests covering the requirements | 5 |
