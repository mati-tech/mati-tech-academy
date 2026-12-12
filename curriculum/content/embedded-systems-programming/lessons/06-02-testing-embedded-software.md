---
title: Testing embedded software
module: 6
position: 2
minutes: 30
objectives:
  - Separate hardware access from logic so the logic can be tested on a PC
  - Write and run unit tests for firmware logic in C
  - Use simulators and hardware-in-the-loop testing
  - Plan tests for edge cases such as overflow and invalid input
skills: [embedded-reliability-testing, embedded-c-techniques]
sources:
  - title: "PlatformIO: Unit testing"
    url: https://docs.platformio.org/en/latest/advanced/unit-testing/index.html
  - title: "Unity: unit test framework for C"
    url: https://www.throwtheswitch.org/unity
  - title: "Wokwi: Automation and CI"
    url: https://docs.wokwi.com/wokwi-ci/getting-started
---

## Why this matters

Testing firmware only by uploading it and watching LEDs is slow and misses edge cases: what happens after 49.7 days, with a full buffer, with a sensor returning garbage? Bugs found in the field are expensive (a recall, a truck roll, an unsafe device). Most firmware logic can be tested on a PC in milliseconds, if the code is structured for it.

## Separate logic from hardware

The key design idea: **keep hardware access thin, keep logic pure**.

- Hardware layer: `digitalRead`, `analogRead`, `millis`, register access, I2C calls.
- Logic layer: functions that take values (readings, times, events) and return decisions, without touching hardware.

The state machine in lesson 4.2 and the ring buffer in lesson 4.3 already follow this: `update(&crossing, button, now)` doesn't care where `button` and `now` came from. On the board, `loop()` passes real readings; in a test, you pass whatever you want.

## Unit tests on a PC

A small conversion function and its tests, using plain `assert` (frameworks such as **Unity** or **GoogleTest** give nicer reports, and PlatformIO's `pio test` runs Unity tests on the PC or on the board):

```c
#include <assert.h>
#include <stdint.h>
#include <stdio.h>

/* Logic under test: convert a 10-bit ADC reading from a TMP36 to tenths of a degree.
   Integer maths only, as on a small MCU. Returns INT16_MIN for an invalid reading. */
int16_t tmp36_tenths_c(int raw) {
    if (raw < 0 || raw > 1023) return INT16_MIN;
    int32_t millivolts = (int32_t)raw * 5000 / 1023;
    return (int16_t)(millivolts - 500);      /* 10 mV per degree = 1 mV per tenth */
}

/* Logic under test: elapsed time that survives millis() overflow. */
int is_due(uint32_t now, uint32_t last, uint32_t interval) {
    return (uint32_t)(now - last) >= interval;
}

int main(void) {
    assert(tmp36_tenths_c(102) == -2);       /* 498 mV -> -0.2 °C */
    assert(tmp36_tenths_c(153) == 247);      /* 747 mV -> 24.7 °C */
    assert(tmp36_tenths_c(0) == -500);       /* 0 V -> -50.0 °C, the sensor's lower limit */
    assert(tmp36_tenths_c(-1) == INT16_MIN); /* invalid inputs are rejected */
    assert(tmp36_tenths_c(1024) == INT16_MIN);

    assert(is_due(1500, 1000, 500));
    assert(!is_due(1499, 1000, 500));
    assert(is_due(200, 4294967000u, 400));   /* across the wrap: 496 ms passed */
    assert(!is_due(4294967100u, 4294967000u, 400));

    printf("all tests passed\n");
    return 0;
}
```

Output:

```text
all tests passed
```

Compile it with `gcc -Wall -Wextra tests.c -o tests && ./tests`. Each `assert` stops the program with the failing line if a check fails. Note how the tests cover the **edges**: the lowest and highest readings, invalid values, the exact boundary of the interval, and the timer wrap.

Be aware of differences between your PC and the target: `int` is 32 bits on the PC but 16 on AVR. Using `int32_t` for the intermediate value (as above) makes the code behave the same on both; the tests then catch real bugs instead of hiding them.

## Simulators and hardware-in-the-loop

- **Simulators** (Wokwi, QEMU, vendor simulators) run the real firmware with virtual parts; Wokwi can run automated scenarios in CI.
- **Hardware-in-the-loop (HIL)** tests run the firmware on a real board connected to a test rig that feeds inputs (voltages, serial messages) and checks outputs automatically.
- **Manual and environmental tests** remain important: temperature extremes, long runs (soak tests), power interruptions, noisy cables.

## What to test

- Normal cases and **boundaries** (0, maximum, just above and below thresholds).
- **Invalid input:** out-of-range sensor values, malformed serial commands, missing devices.
- **Timing edge cases:** overflow, simultaneous events, very fast or very slow inputs.
- **Recovery:** watchdog resets start in the safe state; Wi-Fi drops reconnect.
- **Every state and transition** of your state machines.

## Common mistakes

- **Logic mixed with hardware calls**, so nothing can be tested off the board.
- **Testing only the happy path.**
- **Assuming PC and MCU integer sizes are the same.**
- **No tests run automatically**, so regressions creep in.

## Try it

1. Add a test that `tmp36_tenths_c(1023)` returns 4500 (5000 mV − 500), and check it passes.
2. Write a test plan (5–8 cases) for a debounce function `bool debounce(bool reading, uint32_t now)`.

Possible answers: 1. `assert(tmp36_tenths_c(1023) == 4500);` passes: 1023 × 5000/1023 = 5000 mV. 2. Stable released input stays released; a press held longer than the debounce time is reported once; bounces shorter than the debounce time are ignored; release after a press is reported; a press exactly at the debounce boundary; repeated presses are each reported once; behaviour across a `millis()` wrap; very long presses don't repeat.

## Summary

- Keep hardware access thin and logic pure, passing readings and time in as parameters.
- Unit-test the logic on a PC with asserts or a framework, covering boundaries, invalid input and overflow.
- Use fixed-width types so PC tests match the target.
- Add simulators, hardware-in-the-loop and environmental tests for the rest.

## Key terms

- **Unit test:** An automated test of a small piece of code.
- **Hardware abstraction:** A thin layer separating hardware access from logic.
- **Hardware-in-the-loop (HIL):** Testing firmware on real hardware with automated inputs and checks.
- **Regression:** A bug reintroduced by a later change.
- **Soak test:** Running a device for a long time to find rare failures.
