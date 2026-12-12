---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Structure a complete small firmware project
  - Show the course outcomes in a final quiz
skills: [microcontroller-io, embedded-c-techniques, embedded-communication, embedded-reliability-testing]
sources:
  - title: "Arduino documentation"
    url: https://docs.arduino.cc/
  - title: "Microchip: ATmega328P datasheet"
    url: https://www.microchip.com/en-us/product/ATmega328P
---

## You've reached the end

You started by blinking an LED. Now you can build safe circuits, read digital and analogue inputs, drive PWM outputs and motors through drivers, write non-blocking firmware with interrupts and state machines, work with registers and memory limits, talk to sensors over UART, I2C and SPI, connect devices securely, save power, recover from hangs and test your logic on a PC. This lesson shows how the pieces fit together in one project.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Getting started | Explain embedded systems; set up boards, Arduino IDE and Wokwi; use Ohm's law and breadboards safely |
| 2. Digital I/O | Drive outputs; read buttons with pull-ups; debounce; set, clear, toggle and test register bits |
| 3. Analogue and time | Read the ADC and convert units; use PWM, transistors and servos; time tasks with `millis()` correctly |
| 4. Structure | Use interrupts with `volatile` and atomic access; write state machines; manage memory and ring buffers |
| 5. Communication | Debug and command over serial; use I2C and SPI sensors; publish data with MQTT securely |
| 6. Reliability | Estimate battery life; use sleep and the watchdog; unit-test firmware logic |

## A well-structured firmware project

A small environment monitor (temperature sensor, button, LED, serial reports) organised the way professionals do it:

```text
firmware/
├── src/
│   ├── main.cpp          // setup(): safe state, init; loop(): call tasks, feed watchdog
│   ├── board.h           // pin numbers and hardware constants in one place
│   ├── sensors.cpp/.h    // I2C sensor driver: init, read, validate
│   ├── ui.cpp/.h         // debounced button, LED patterns (non-blocking)
│   ├── app.cpp/.h        // state machine: IDLE, MEASURING, ALARM; pure logic, testable
│   └── report.cpp/.h     // serial output and commands with a bounded buffer
├── test/
│   └── test_app.c        // unit tests for app logic and conversions on a PC
└── README.md             // wiring diagram, build steps, behaviour, known limits
```

`loop()` stays short:

```cpp
void loop() {
  uint32_t now = millis();
  ui_update(now);                     // read button, update LED
  if (sensors_due(now)) {
    Reading r = sensors_read();       // validated reading or an error flag
    app_on_reading(&app, r, now);     // state machine decides
  }
  app_update(&app, ui_events(), now);
  report_update(&app, now);           // print periodically, handle commands
  wdt_reset();                        // everything ran: still healthy
}
```

Every task is non-blocking; hardware details live in thin modules; the logic in `app` can be tested on a PC.

## Where to go next

- **A 32-bit platform** (Raspberry Pi Pico with the C/C++ SDK, or STM32 with its HAL) and a hardware debugger.
- **An RTOS** such as FreeRTOS or Zephyr for multitasking.
- **Electronics** in more depth: schematics, PCB design, measuring with a multimeter and oscilloscope.
- **Robotics and control**: sensors, motors and feedback loops (PID).

## Common mistakes to avoid from now on

- `delay()` in anything that must stay responsive.
- Missing resistors, drivers, common grounds and level shifting.
- Shared ISR variables without `volatile` and atomic access.
- Unbounded buffers and dynamic allocation in long-running code.
- No safe state, no watchdog, no tests.

## Try it

Take the "Knight Rider" or traffic-light sketch you wrote earlier and refactor it: named pins in one header, a non-blocking state machine, a debounced button to pause it, a watchdog, and one PC unit test for the state machine.

## Summary

- Sense, decide, act, without blocking, with logic separated from hardware.
- Safe circuits, careful types and memory, robust timing, clear state machines, and tests make reliable devices.

## Key terms

- **Hardware abstraction layer (HAL):** Code that hides chip-specific details behind a simpler interface.
- **RTOS:** Real-time operating system.
