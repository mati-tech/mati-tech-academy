---
title: "Capstone: design and build a reliable embedded device"
kind: capstone
submit: [link, text]
points: 100
minutes: 900
---

## The brief

Design, build and document a small embedded device that solves a real problem, the way a firmware team would: clear requirements, safe hardware, structured non-blocking firmware, communication, reliability features and tests. You may build it on real hardware or entirely in the Wokwi simulator.

## Choose a device

Pick one (or propose your own of similar size):

- a **room environment monitor**: temperature, humidity or CO₂ via I2C, a display or LEDs, alarms for thresholds, serial or MQTT reports;
- a **plant watering controller**: soil moisture sensor, pump or valve through a driver, safety time limits, manual button;
- a **smart door/locker alarm**: reed switch or distance sensor, keypad or button code, buzzer, state machine with arming delays;
- a **data logger**: periodic sensor readings stored with timestamps (EEPROM or SD card over SPI), commands to dump and clear data.

## Requirements

1. **Requirements document:** what the device must do, inputs and outputs, timing, power source, and failure behaviour (what happens if a sensor fails or power is lost).
2. **Hardware:** a wiring diagram with all resistor and driver choices justified (Ohm's law, current limits, voltage levels), a common ground and no part driven beyond its limits.
3. **Firmware structure:** separate modules for board configuration, drivers, application logic and reporting; a state machine for the main behaviour; no `delay()` in the main loop; at least one interrupt or justified polling decision; no dynamic allocation in the main loop.
4. **Communication:** serial commands (with a bounded parser) and at least one bus device (I2C or SPI); optional MQTT over TLS on an ESP32.
5. **Reliability:** validated sensor readings, a safe state at start-up and on errors, a watchdog, and settings stored in EEPROM with a version check (if the device has settings).
6. **Testing:** at least ten PC unit tests of the application logic and conversions, plus a manual test plan with results (including failure tests such as unplugging a sensor).
7. **Power:** measure or estimate the average current and the battery life for a battery of your choice, and describe one improvement.

## What to hand in

1. A link to a repository (and the Wokwi project if used) with the code, tests and a README covering wiring, build and upload steps, commands and behaviour.
2. A report of 5–8 pages: requirements, design (diagram, state diagram), key decisions, test results, power estimate, known limitations, and a reflection on what you would change for a real product.
3. A short video (1–3 minutes) of the device working, including one failure and recovery.

## How it's graded

| Criterion | Points |
| --- | --- |
| Clear requirements, including failure behaviour | 10 |
| Safe, justified hardware design | 15 |
| Well-structured, non-blocking firmware with a state machine | 20 |
| Communication: bounded serial commands and a bus device | 15 |
| Reliability: validation, safe state, watchdog, persistent settings | 15 |
| Tests: unit tests and a manual test plan with results | 15 |
| Power estimate, documentation and reflection | 10 |
