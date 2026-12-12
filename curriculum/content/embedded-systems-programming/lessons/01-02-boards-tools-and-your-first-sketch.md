---
title: "Boards, tools and your first sketch"
module: 1
position: 2
minutes: 30
objectives:
  - Choose a development board for learning and projects
  - Set up the Arduino IDE or the Wokwi simulator
  - Write, compile, upload and run a first sketch
  - Explain what happens between source code and a running chip
skills: [microcontroller-io]
sources:
  - title: "Arduino: Getting started with Arduino IDE 2"
    url: https://docs.arduino.cc/software/ide-v2/tutorials/getting-started-ide-v2/
  - title: "Arduino: Blink example"
    url: https://docs.arduino.cc/built-in-examples/basics/Blink/
  - title: "Wokwi: Getting started"
    url: https://docs.wokwi.com/
---

## Why this matters

Embedded beginners often get stuck before writing a line of code: which board, which software, which driver, why won't it upload? This lesson gets you to a working program quickly, either on real hardware or in a free browser simulator, and explains what the tools do so you can fix problems later.

## Choosing a board

| Board | Chip | Logic voltage | Good for |
| --- | --- | --- | --- |
| **Arduino Uno R3** (and clones) | ATmega328P, 8-bit, 16 MHz | 5 V | Learning: huge community, robust, used in this course |
| **Arduino Uno R4** | Renesas RA4M1, 32-bit Arm, 48 MHz | 5 V | More memory and speed, Uno-compatible layout |
| **Raspberry Pi Pico / Pico 2** | RP2040 / RP2350, 32-bit Arm | 3.3 V | Cheap, fast, C/C++ or MicroPython |
| **ESP32 boards** | Espressif ESP32 family | 3.3 V | Wi-Fi and Bluetooth projects (lesson 5.3) |
| **STM32 "Nucleo" or "Blue Pill"** | STM32 Arm Cortex-M | 3.3 V | Professional-style development |

**Voltage matters:** connecting a 5 V signal to a 3.3 V board's pin can damage it. Check before wiring modules from one world to the other.

No hardware? **Wokwi** (wokwi.com) simulates Arduino Uno, Pico, ESP32 and many parts (LEDs, buttons, sensors, displays) in the browser. Every exercise in this course works there.

## Installing the tools

- **Arduino IDE 2:** download from arduino.cc. It includes the compiler and upload tools for Uno boards. Select **Tools → Board → Arduino Uno** and the right **Port** (COM3 on Windows, `/dev/ttyACM0` or `/dev/ttyUSB0` on Linux, `/dev/cu.usbmodem…` on macOS).
- **Clones** with a CH340 USB chip may need its driver on some systems.
- **Linux:** add your user to the `dialout` group (then log out and in) to access serial ports.
- Later you may prefer **PlatformIO** in VS Code, which supports many boards and unit testing.

## Your first sketch

The classic "hello world" of embedded systems blinks the built-in LED (pin 13 on the Uno):

```cpp
const int LED_PIN = LED_BUILTIN;   // 13 on the Uno

void setup() {
  pinMode(LED_PIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_PIN, HIGH);     // LED on
  delay(500);                      // wait 500 ms
  digitalWrite(LED_PIN, LOW);      // LED off
  delay(500);
}
```

Click **Verify** (compile), then **Upload**. The LED blinks once per second. In Wokwi, start a new Arduino Uno project, paste the code and press the green play button.

The compiler reports the memory used, for example "Sketch uses 924 bytes (2%) of program storage space… Global variables use 9 bytes (0%) of dynamic memory". Watch these numbers: they're your budget (exact values depend on the core version).

## What the tools do

1. Your `.ino` sketch is turned into C++ (the IDE adds `#include <Arduino.h>` and function prototypes).
2. The **cross-compiler** (`avr-gcc` for the Uno) compiles it for the AVR processor, not for your PC.
3. The linker combines it with the Arduino core library into a **hex file** of machine code.
4. The uploader (`avrdude`) sends it over USB to the **bootloader**, a small program already on the chip that writes it into flash.
5. The chip resets and runs `setup()`, then `loop()` forever.

"Arduino" functions like `digitalWrite` are a convenient layer over the chip's **registers**; lesson 2.3 shows what's underneath.

## Common mistakes

- **Wrong board or port selected** ("programmer is not responding", "port busy").
- **Serial Monitor open** in another program, blocking the port.
- **Charge-only USB cables** that have no data wires.
- **Mixing 5 V and 3.3 V** devices without level shifting.

## Try it

1. Change the sketch to blink with 100 ms on and 900 ms off.
2. Make the LED blink "SOS" in Morse code (three short, three long, three short), then pause two seconds. (Short = 200 ms on, long = 600 ms on, 200 ms between symbols.)

Possible answers: 1. Replace the two delays with `delay(100)` and `delay(900)`. 2. Write a helper `void blink(int onMs) { digitalWrite(LED_PIN, HIGH); delay(onMs); digitalWrite(LED_PIN, LOW); delay(200); }`, then in `loop()` call `blink(200)` three times, `blink(600)` three times, `blink(200)` three times, and `delay(2000)`.

## Summary

- The Arduino Uno (5 V, 8-bit) is the course's reference board; Pico and ESP32 are 3.3 V boards.
- Wokwi simulates boards and parts in the browser when you have no hardware.
- Select board and port, verify, upload; watch the memory report.
- A cross-compiler builds machine code for the target chip; a bootloader writes it into flash.

## Key terms

- **Development board:** A circuit board that makes a microcontroller easy to program and connect.
- **Sketch:** An Arduino program.
- **Cross-compiler:** A compiler that produces code for a different processor than it runs on.
- **Bootloader:** A small program that loads new firmware into flash.
- **Logic level:** The voltage that represents HIGH (5 V or 3.3 V).
