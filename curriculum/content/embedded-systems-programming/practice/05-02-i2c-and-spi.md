---
title: Read a real sensor over I2C
kind: homework
submit: [link, text]
points: 20
minutes: 120
---

## Task

Use an I2C sensor such as a BME280, BMP280, SHT31 or MPU6050 (real or in Wokwi; Wokwi includes several I2C sensors).

1. Wire it, run the I2C scanner and report the address found.
2. Using only the `Wire` library, read its chip-ID (or "who am I") register and compare it with the value in the datasheet. Quote the datasheet section you used.
3. Using a library, read real values (temperature and pressure, or acceleration) every 2 seconds without blocking, and print them as CSV over serial.
4. Validate readings: detect a missing or disconnected sensor (unplug it while running) and implausible values, print an error, and recover automatically when the sensor returns.
5. Explain in a short paragraph how an I2C register read works (start, address, register, repeated start, read, stop) and what pull-up resistors do.

## What to hand in

Your wiring (photo or Wokwi link), code, serial output including the error and recovery, and your explanation.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct wiring and scanner result | 3 |
| Chip-ID read with Wire, matched to the datasheet | 5 |
| Non-blocking periodic readings as CSV | 4 |
| Error detection and automatic recovery | 5 |
| Correct protocol explanation | 3 |
