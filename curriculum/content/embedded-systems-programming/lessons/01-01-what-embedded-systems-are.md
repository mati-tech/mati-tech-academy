---
title: What embedded systems are
module: 1
position: 1
minutes: 20
preview: true
objectives:
  - Define an embedded system and give everyday examples
  - Compare microcontrollers with general-purpose computers
  - Describe the sense–decide–act loop of firmware
  - Name the constraints that shape embedded software
skills: [microcontroller-io]
sources:
  - title: "Arduino documentation: What is Arduino?"
    url: https://docs.arduino.cc/learn/starting-guide/whats-arduino/
  - title: "Microchip: ATmega328P product page and datasheet"
    url: https://www.microchip.com/en-us/product/ATmega328P
---

## Why this matters

There are far more computers you never see than ones you do: in washing machines, cars, thermostats, medical devices, keyboards, drones and factory machines. Each runs software written for one job, often for years without an update or a reboot. Embedded programming is where code meets the physical world, and it's the foundation of IoT, robotics and automotive careers.

## What an embedded system is

An **embedded system** is a computer built into a larger device to do a specific job. Examples:

- a microwave oven reading the keypad, running the timer and switching the magnetron;
- a car's anti-lock braking controller reading wheel speeds hundreds of times a second;
- a fitness band measuring motion and heart rate and sending data by Bluetooth;
- a smart plug switching a relay when a message arrives over Wi-Fi.

The software is usually called **firmware**: it's stored in the device's flash memory and starts as soon as power is applied.

## Microcontrollers and computers

Most embedded systems are built around a **microcontroller (MCU)**: a single chip with a processor, memory and input/output peripherals.

| | Laptop | Arduino Uno (ATmega328P) | Raspberry Pi Pico (RP2040) |
| --- | --- | --- | --- |
| Processor | Multi-core, several GHz, 64-bit | 8-bit AVR at 16 MHz | Dual-core 32-bit ARM Cortex-M0+ at 133 MHz |
| RAM | 8–32 GB | 2 KB | 264 KB |
| Program storage | SSD, hundreds of GB | 32 KB flash | 2 MB flash |
| Operating system | Windows, macOS, Linux | None ("bare metal") | None, or a small RTOS |
| Power use | Tens of watts | Milliwatts | Tens of milliwatts |
| Price | Hundreds | A few (chip) | A few |

Yes: 2 **kilobytes** of RAM. Embedded programming is about doing useful work with very little, reliably. Larger embedded systems (routers, car infotainment, Raspberry Pi boards) use **microprocessors** with external memory and run embedded Linux; this course focuses on microcontrollers.

## The firmware loop

Most firmware follows the same pattern, forever:

1. **Sense:** read inputs: buttons, sensors, messages.
2. **Decide:** update state and compute what to do.
3. **Act:** drive outputs: LEDs, motors, relays, displays, messages.

In Arduino code this is the `setup()` function (once at start-up) and the `loop()` function (repeated forever):

```cpp
void setup() {
  // configure pins, start serial, initialise sensors
}

void loop() {
  // sense, decide, act, then repeat
}
```

## Constraints that shape the code

- **Memory:** kilobytes, not gigabytes; avoid large buffers and dynamic allocation.
- **Timing:** some systems must react within microseconds or milliseconds (**real-time** requirements).
- **Power:** battery devices sleep most of the time.
- **Reliability:** no user to press "restart"; firmware must recover from errors on its own.
- **Safety:** firmware controls physical things; a bug can break hardware or hurt people.
- **Cost:** a cheaper chip saves real money when you make a million devices.

## Common mistakes

- **Writing firmware like desktop code:** big strings, unlimited loops waiting for input, memory allocated freely.
- **Ignoring electrical limits:** a pin can't power a motor directly (lesson 3.2).
- **Assuming the program can just crash and restart.**

## Try it

For each device, list one input, one output and one constraint: (1) a digital thermostat, (2) a bicycle light, (3) a door-entry keypad.

Possible answers: 1. Input: temperature sensor and buttons; output: display and boiler relay; constraint: must run reliably for years. 2. Input: button (maybe a light sensor); output: LED via PWM; constraint: battery life. 3. Input: keypad; output: door lock and buzzer; constraint: security and fail-safe behaviour on power loss.

## Summary

- Embedded systems are computers inside devices, running firmware for a specific job.
- Microcontrollers combine CPU, memory and peripherals on one chip, with tiny resources.
- Firmware loops through sense, decide and act; in Arduino, `setup()` then `loop()`.
- Memory, timing, power, reliability, safety and cost shape every decision.

## Key terms

- **Embedded system:** A computer built into a device for a dedicated function.
- **Firmware:** Software stored in a device's non-volatile memory.
- **Microcontroller (MCU):** A chip with a processor, memory and peripherals.
- **Bare metal:** Running without an operating system.
- **Real-time:** Required to respond within a guaranteed time.
