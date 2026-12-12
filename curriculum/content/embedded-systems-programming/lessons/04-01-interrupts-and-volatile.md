---
title: Interrupts and volatile
module: 4
position: 1
minutes: 30
objectives:
  - Explain what interrupts are and when to use them
  - Attach an external interrupt to a pin
  - Share data between an ISR and the main loop safely with volatile and atomic access
  - Keep interrupt service routines short
skills: [embedded-c-techniques]
sources:
  - title: "Arduino reference: attachInterrupt()"
    url: https://docs.arduino.cc/language-reference/en/functions/external-interrupts/attachInterrupt/
  - title: "avr-libc: Interrupts and util/atomic.h"
    url: https://avrdudes.github.io/avr-libc/avr-libc-user-manual/group__avr__interrupts.html
---

## Why this matters

Polling (checking an input on every pass of `loop()`) works until the event is very short or the loop is busy: a pulse from a rotary encoder or a flow sensor can come and go between two checks. **Interrupts** let the hardware stop the main program the instant something happens, run a small function, and resume. They're powerful, and the source of some of the hardest bugs in embedded systems if used carelessly.

## How interrupts work

When an interrupt source triggers (a pin changes, a timer expires, a byte arrives on the serial port), the processor:

1. finishes the current instruction,
2. saves where it was,
3. jumps to the **interrupt service routine (ISR)** for that source,
4. returns to exactly where it left off.

The Arduino core itself uses interrupts: a timer interrupt updates `millis()`, and the serial port receives bytes into a buffer by interrupt.

## External interrupts on the Uno

Pins **2 and 3** can trigger external interrupts:

```cpp
const int SENSOR = 2;
volatile unsigned long pulses = 0;

void onPulse() {          // the ISR: short and fast
  pulses++;
}

void setup() {
  Serial.begin(115200);
  pinMode(SENSOR, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(SENSOR), onPulse, FALLING);
}

void loop() {
  static unsigned long lastReport = 0;
  if (millis() - lastReport >= 1000) {
    lastReport = millis();
    noInterrupts();               // copy the shared value safely
    unsigned long count = pulses;
    pulses = 0;
    interrupts();
    Serial.print("pulses per second: ");
    Serial.println(count);
  }
}
```

Modes: `RISING`, `FALLING`, `CHANGE` and `LOW`. (Many other chips, such as the ESP32 and RP2040, allow interrupts on almost any pin.)

## volatile

The compiler optimises: if `loop()` reads `pulses` repeatedly and never changes it, the compiler may keep a copy in a register and never read memory again, so the loop would never see the ISR's updates. **`volatile`** tells the compiler the variable can change at any moment, so it must read it from memory every time. Every variable shared between an ISR and the main code must be `volatile`. Hardware registers are declared `volatile` for the same reason.

## Atomic access

On an 8-bit AVR, a 32-bit `unsigned long` is read in four separate byte operations. If the interrupt fires halfway, you can read two bytes of the old value and two of the new: a corrupted number. So, for shared multi-byte values:

- briefly disable interrupts while copying (`noInterrupts()` … `interrupts()` in Arduino, or `ATOMIC_BLOCK(ATOMIC_RESTORESTATE) { … }` from `<util/atomic.h>`);
- keep that window as short as possible: copy, then re-enable.

Single-byte variables (`uint8_t`) are read in one operation on AVR, but read–modify–write sequences like `count++` in the main code still need protection.

## Rules for ISRs

- **Short and fast:** set a flag, count, or store a value; do the real work in `loop()`.
- **No `delay()`**, and no `Serial.print()` (it may wait on an interrupt that's blocked while your ISR runs).
- `millis()` doesn't advance inside an ISR (it can be read but won't increase during it).
- **No heavy calculations**, memory allocation or long loops.

A typical pattern: the ISR sets `volatile bool dataReady = true;`, and `loop()` checks the flag, clears it and processes the data.

## Debouncing and interrupts

Mechanical buttons bounce (lesson 2.2), so an interrupt on a button fires several times per press. For buttons, polling with software debouncing is usually simpler; interrupts suit clean, fast signals (sensors, encoders, wake-up from sleep).

## Common mistakes

- **Forgetting `volatile`.**
- **Reading multi-byte shared variables without disabling interrupts.**
- **Long ISRs** with printing or delays.
- **Using interrupts for bouncy buttons** and getting multiple counts.

## Try it

1. Why might `while (!dataReady) {}` loop forever if `dataReady` isn't `volatile`?
2. Change the example to measure the time between two pulses in microseconds (for an RPM meter).

Possible answers: 1. The compiler can see that the loop doesn't change `dataReady`, load it once into a register and never re-read it, so the ISR's change is never seen. 2. In the ISR: `unsigned long t = micros(); period = t - lastPulse; lastPulse = t;` with `volatile unsigned long period, lastPulse;`. In `loop()`, copy `period` with interrupts disabled, then compute RPM as `60000000UL / period` (for one pulse per revolution).

## Summary

- Interrupts run an ISR the instant an event happens, then resume the main program.
- Use `attachInterrupt(digitalPinToInterrupt(pin), isr, mode)` on pins 2 and 3 of the Uno.
- Shared variables must be `volatile`; copy multi-byte ones with interrupts briefly disabled.
- Keep ISRs tiny: set flags and counters, do the work in `loop()`.

## Key terms

- **Interrupt:** A hardware signal that pauses normal execution to run a handler.
- **ISR:** Interrupt service routine.
- **Polling:** Repeatedly checking a condition in the main loop.
- **volatile:** A qualifier telling the compiler a variable may change outside the normal flow.
- **Atomic operation:** An operation that can't be interrupted halfway.
- **Race condition:** A bug where the result depends on the timing of concurrent events.
