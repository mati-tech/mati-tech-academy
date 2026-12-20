---
title: Why digital electronics
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Explain the difference between analogue and digital signals
  - Describe where digital circuits are used
  - Map the layers from transistors to software
skills: [digital-logic-design]
sources:
  - title: "All About Circuits: Digital textbook"
    url: https://www.allaboutcircuits.com/textbook/digital/
  - title: "Nand2Tetris: The Elements of Computing Systems"
    url: https://www.nand2tetris.org/
---

## Why this matters

Every phone, car controller, router, smart meter and game console is built from digital circuits: billions of tiny switches that each represent a 0 or a 1. Understanding them lets you write better firmware, debug hardware, design chips and FPGAs, and see what really happens when code runs.

## Analogue and digital

An **analogue** signal can take any value in a range: the voltage from a microphone, the temperature from a sensor. A **digital** signal is treated as one of a few values, usually two: **low (0)** and **high (1)**.

In a 3.3 V system, for example, anything below about 0.8 V counts as 0 and anything above about 2.0 V counts as 1. The gap in between is the forbidden zone. Because a slightly noisy 3.1 V still reads as 1, digital circuits are:

- **Robust to noise**: small disturbances don't change the value.
- **Easy to copy and store** exactly: a file copied a million times stays identical.
- **Easy to build at scale**: identical switches, repeated billions of times.

The real world is analogue, so systems convert at the edges: an **ADC** (analogue-to-digital converter) samples a sensor, and a **DAC** turns numbers back into a voltage for a speaker.

## From transistors to software

| Layer | Example |
|---|---|
| Physics | Electrons in silicon |
| Transistors | MOSFET switches |
| Logic gates | AND, OR, NOT built from transistors |
| Building blocks | Adders, multiplexers, flip-flops, registers |
| Microarchitecture | ALU, control unit, caches |
| Instruction set | x86, ARM, RISC-V instructions |
| Software | Operating systems, compilers, your programs |

This course covers the gates and building blocks layers, and touches transistors below and computer architecture above. The **Computer Architecture** course continues upwards.

## Where you'll meet digital electronics

- **Embedded and firmware engineering**: GPIO pins, buses (I2C, SPI, UART), timers.
- **Hardware engineering**: PCB design, chip and FPGA design.
- **Robotics and IoT**: sensors, motor drivers, microcontrollers such as STM32, ESP32 and Arduino.
- **Security**: side channels, hardware hacking, reverse engineering.

## How you'll practise

You don't need to buy hardware. Use a free **logic simulator** (Logisim Evolution or Digital) to build circuits by dragging gates, and **Falstad** to see voltages and currents move. Python examples in the lessons simulate logic so you can check truth tables. If you want real parts, a breadboard, LEDs, resistors, a few 74HC-series chips and an Arduino are inexpensive.

## Common mistakes

- **Thinking digital means "not electrical"**: 0 and 1 are voltage ranges, and real-world effects (noise, delay, current) still matter.
- **Ignoring the forbidden zone**: a voltage in between can be read either way.
- **Skipping the fundamentals** and jumping to FPGAs.

## Try it

A 5 V logic family reads below 1.5 V as 0 and above 3.5 V as 1. Classify 0.4 V, 2.5 V and 4.8 V.

Possible answer: 0.4 V is 0, 4.8 V is 1, and 2.5 V is in the forbidden zone: undefined, a design error.

## Summary

- Digital circuits treat voltage ranges as 0 and 1, which makes them robust, copyable and scalable.
- ADCs and DACs connect digital systems to the analogue world.
- Computers are layers from transistors through gates and building blocks up to software.

## Key terms

- **Analogue signal:** A signal that can take any value in a range.
- **Digital signal:** A signal interpreted as one of a few discrete values, usually 0 and 1.
- **Logic level:** The voltage range that counts as 0 or 1.
- **ADC / DAC:** Converters from analogue to digital and back.
- **Logic gate:** A circuit computing a simple Boolean function.
