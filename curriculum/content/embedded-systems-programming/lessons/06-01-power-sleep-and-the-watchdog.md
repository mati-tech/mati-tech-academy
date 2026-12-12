---
title: "Power, sleep and the watchdog"
module: 6
position: 1
minutes: 30
objectives:
  - Estimate battery life from current consumption and duty cycle
  - Reduce power with sleep modes and by switching off peripherals
  - Use a watchdog timer to recover from hangs
  - Design safe states and handle brown-outs
skills: [embedded-reliability-testing]
sources:
  - title: "Microchip: ATmega328P datasheet (power management and watchdog)"
    url: https://www.microchip.com/en-us/product/ATmega328P
  - title: "avr-libc: avr/sleep.h and avr/wdt.h"
    url: https://avrdudes.github.io/avr-libc/avr-libc-user-manual/group__avr__sleep.html
---

## Why this matters

A sensor that runs for two years on a coin cell, or one that needs new batteries every week: the difference is almost entirely firmware. And a device that hangs once a month because of a rare bug or electrical noise needs a way to recover by itself. Power management and the watchdog are what separate a prototype from a product.

## Estimating battery life

Battery capacity is given in milliamp-hours (mAh). Battery life ≈ capacity / average current. The average depends on the **duty cycle** of being awake:

Example: a device wakes every 60 seconds, measures and transmits for 1 second at 20 mA, and sleeps the other 59 seconds at 0.1 mA:

average = (20 mA × 1 s + 0.1 mA × 59 s) / 60 s ≈ 0.43 mA

With a 2000 mAh battery: 2000 / 0.43 ≈ 4,600 hours ≈ 190 days. Real life is shorter: batteries lose capacity in cold weather and as they age, and voltage drops under load. Leave a safety margin.

Two lessons from the arithmetic:

- **Sleep current dominates** when the device sleeps most of the time: 0.1 mA × 59 s contributes as much as a quarter of the awake energy here.
- **Wake less often and for less time:** halving the awake time nearly halves the average.

## Where the current goes

A complete Arduino Uno board draws tens of milliamps even if the chip sleeps, because of its USB chip, voltage regulator and power LED. Battery products use a bare microcontroller (or a board designed for low power), an efficient regulator, and sensors that can be powered down.

## Sleep modes

Microcontrollers can stop parts of themselves:

| AVR mode | What stops | Wakes on |
| --- | --- | --- |
| Idle | CPU only | Any interrupt |
| Power-save | Most clocks, Timer2 keeps running | Timer2, external interrupts, watchdog |
| Power-down | Almost everything | External interrupts, pin changes, watchdog |

In power-down, an ATmega328P draws well under 1 µA (with the watchdog off) according to its datasheet. A typical pattern: sleep in power-down, wake by the watchdog (every 8 s maximum) or a button interrupt, do the work quickly, sleep again. Also:

- disable unused peripherals (ADC, brown-out detector during sleep where acceptable) and set unused pins to a defined state;
- run at lower clock speed or voltage when possible;
- on ESP32 boards, **deep sleep** turns off Wi-Fi and most of the chip; Wi-Fi is the biggest power cost, so connect, send and sleep quickly.

## The watchdog timer

A **watchdog timer (WDT)** is an independent hardware timer that resets the microcontroller unless the firmware "feeds" it regularly. If the code hangs (an infinite loop, a deadlock waiting for a sensor), the feeding stops and the chip restarts automatically:

```cpp
#include <avr/wdt.h>

void setup() {
  wdt_enable(WDTO_2S);          // reset if not fed for 2 seconds
}

void loop() {
  readSensors();
  updateOutputs();
  wdt_reset();                  // "feed the dog": we are still alive
}
```

Rules:

- Feed it in **one place** in the main loop, only when everything is healthy, never inside an ISR or a loop that waits for something.
- Choose a timeout longer than the slowest normal loop pass.
- After a reset, check why it happened (the `MCUSR` register on AVR records the cause), log it, and make sure the device starts in a **safe state**.

(Very old Uno bootloaders mishandled watchdog resets; current Unos use the Optiboot bootloader, which handles them correctly.)

## Safe states and brown-outs

- **Safe state:** outputs that do no harm when the device starts, resets or detects an error: heater off, motor stopped, valve closed. Set it first thing in `setup()`.
- **Brown-out detection (BOD):** when the supply voltage drops too low, the chip can behave unpredictably; the brown-out detector holds it in reset until the voltage recovers. Keep it enabled for anything that matters.
- **Validate inputs:** a sensor that suddenly reports 999 °C is more likely broken than on fire; treat implausible values as errors.

## Common mistakes

- **Measuring battery life with a dev board** that wastes most of the current.
- **Feeding the watchdog in an interrupt**, so it never fires even when the main loop is stuck.
- **No safe state** after a reset.
- **Leaving radios on** between transmissions.

## Try it

1. A device draws 15 mA for 200 ms every 10 minutes and 5 µA asleep. How long does a 1000 mAh battery last (ignoring self-discharge)?
2. Where would you put `wdt_reset()` in a firmware with a state machine, a sensor task and a serial command reader? Why?

Possible answers: 1. Average ≈ (15 mA × 0.2 s + 0.005 mA × 599.8 s)/600 s = (3 + 3.0)/600 ≈ 0.010 mA, so about 100,000 hours, more than 11 years on paper. In practice, battery self-discharge and shelf life (often 5–10 years) become the limit. 2. Once at the end of `loop()`, after all tasks have run, so that a hang in any task stops the feeding and triggers a reset.

## Summary

- Battery life ≈ capacity / average current; sleep current and wake time dominate.
- Use sleep modes, power down peripherals and radios, and low-power hardware.
- A watchdog resets a hung device; feed it in one healthy place, then start in a safe state.
- Keep brown-out detection on and validate inputs.

## Key terms

- **mAh:** Milliamp-hours, a measure of battery capacity.
- **Sleep mode:** A low-power state with parts of the chip stopped.
- **Watchdog timer:** A hardware timer that resets the chip if not refreshed.
- **Safe state:** Harmless output settings used at start-up and on errors.
- **Brown-out:** A temporary drop in supply voltage.
