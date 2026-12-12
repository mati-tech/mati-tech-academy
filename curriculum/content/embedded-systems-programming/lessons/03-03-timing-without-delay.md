---
title: Timing without delay
module: 3
position: 3
minutes: 30
objectives:
  - Explain why delay() makes firmware unresponsive
  - Write non-blocking timing with millis()
  - Handle millis() overflow correctly with unsigned arithmetic
  - Run several independent tasks in one loop
skills: [embedded-c-techniques]
sources:
  - title: "Arduino: Blink Without Delay"
    url: https://docs.arduino.cc/built-in-examples/digital/BlinkWithoutDelay/
  - title: "Arduino reference: millis()"
    url: https://docs.arduino.cc/language-reference/en/functions/time/millis/
---

## Why this matters

`delay(1000)` stops the processor for a second: it can't read buttons, update displays or answer messages. Real devices do many things "at once": blink a status LED, read a sensor every 2 seconds, react to a button instantly. The solution is **non-blocking** code: check the time on every pass of `loop()` and act when it's due. It's the most important pattern in simple firmware.

## millis()

`millis()` returns the number of milliseconds since the board started, as an `unsigned long` (32 bits). Instead of waiting, remember when something last happened and compare:

```cpp
const int LED = 13;
const unsigned long INTERVAL = 500;
unsigned long lastToggle = 0;
bool ledOn = false;

void setup() {
  pinMode(LED, OUTPUT);
}

void loop() {
  unsigned long now = millis();
  if (now - lastToggle >= INTERVAL) {
    lastToggle = now;                 // or lastToggle += INTERVAL for no drift
    ledOn = !ledOn;
    digitalWrite(LED, ledOn ? HIGH : LOW);
  }
  // other work runs here, without waiting
}
```

`loop()` now runs thousands of times a second, and the LED toggles when 500 ms have passed. Using `lastToggle += INTERVAL` instead of `= now` keeps the average period exact even if a pass runs late.

## Overflow: why `now - last` is right

A 32-bit counter wraps around to 0 after 2³² ms, about **49.7 days**. A device that runs longer will see `millis()` go from 4,294,967,295 back to 0. Comparisons like `if (now >= last + INTERVAL)` break at that moment, but `if (now - last >= INTERVAL)` keeps working, because unsigned subtraction wraps too. You can prove it on your computer with 32-bit unsigned numbers:

```c
#include <stdio.h>
#include <stdint.h>

static void check(uint32_t last, uint32_t now, uint32_t interval) {
    printf("last=%u now=%u: elapsed %u ms | subtraction test: %s | addition test: %s\n",
           (unsigned)last, (unsigned)now, (unsigned)(now - last),
           (now - last >= interval) ? "due" : "not due",
           (now >= last + interval) ? "due" : "not due");
}

int main(void) {
    uint32_t interval = 400u;
    check(4294967000u, 4294967100u, interval);   /* 100 ms later, just before the wrap */
    check(4294967000u, 200u, interval);          /* 496 ms later, after the wrap */
    return 0;
}
```

Output:

```text
last=4294967000 now=4294967100: elapsed 100 ms | subtraction test: not due | addition test: due
last=4294967000 now=200: elapsed 496 ms | subtraction test: due | addition test: due
```

In the first case only 100 ms have passed, but the addition test already says "due": `last + interval` wrapped round to 104, and any `now` is larger than that. The subtraction test gives the right answer in both cases, because unsigned subtraction wraps in exactly the same way as the counter. Always store times in `unsigned long` (or `uint32_t`) and compare **differences**.

## Several tasks at once

Each task keeps its own timestamp:

```cpp
unsigned long lastBlink = 0, lastSensor = 0;

void loop() {
  unsigned long now = millis();

  if (now - lastBlink >= 250) {         // task 1: status LED, 4 Hz
    lastBlink = now;
    digitalWrite(13, !digitalRead(13));
  }

  if (now - lastSensor >= 2000) {       // task 2: read and print a sensor every 2 s
    lastSensor = now;
    Serial.println(analogRead(A0));
  }

  checkButton();                        // task 3: debounced button (lesson 2.2), every pass
}
```

This is **cooperative multitasking**: every task must return quickly and never block. For more complex systems, a real-time operating system (RTOS) such as FreeRTOS runs tasks with priorities, but the non-blocking style is still the foundation.

`micros()` works the same way in microseconds (wrapping after about 71.6 minutes).

## Common mistakes

- **Mixing `delay()` into non-blocking code**: one `delay(1000)` stalls every task.
- **Storing times in `int`** (16 bits on AVR): it overflows after 32.7 seconds.
- **`now >= last + interval`** comparisons that fail at overflow.
- **Long loops inside a task** (for example printing a huge table), which delay all other tasks.

## Try it

1. Blink LEDs on pins 12 and 13 at different rates (300 ms and 700 ms) at the same time, without `delay()`.
2. Make a button print "long press" if held for more than 1 second, and "short press" otherwise.

Possible answers: 1. Two timestamps and two intervals, each with its own `if (now - last >= interval)` block. 2. Record `pressStart = millis()` on the pressed edge; on the released edge, compute `millis() - pressStart` and print "long press" if it's at least 1000, otherwise "short press" (with debouncing).

## Summary

- `delay()` blocks everything; use `millis()` and check elapsed time on each pass.
- Compare with `now - last >= interval` in unsigned arithmetic: it survives the 49.7-day wrap.
- Give each task its own timestamp; keep every task short.

## Key terms

- **Blocking:** Code that waits and prevents anything else from running.
- **Non-blocking:** Code that checks conditions and returns immediately.
- **millis():** Milliseconds since start-up, as a 32-bit unsigned counter.
- **Overflow (wrap-around):** An unsigned counter returning to 0 after its maximum.
- **Cooperative multitasking:** Tasks sharing the processor by returning quickly.
