---
title: Serial communication and debugging
module: 5
position: 1
minutes: 25
objectives:
  - Explain how UART serial communication works
  - Print debug information and data with Serial
  - Receive and parse commands without blocking
  - Use serial output and other techniques to debug firmware
skills: [embedded-communication]
sources:
  - title: "Arduino reference: Serial"
    url: https://docs.arduino.cc/language-reference/en/functions/communication/serial/
  - title: "SparkFun: Serial communication"
    url: https://learn.sparkfun.com/tutorials/serial-communication
---

## Why this matters

There's no screen or debugger window on a microcontroller by default. The serial port is your first window into what the firmware is doing, and also how devices talk to computers, GPS modules, Bluetooth modules and each other. Every embedded engineer uses it daily.

## How UART works

**UART** (universal asynchronous receiver-transmitter) sends bytes one bit at a time over a **TX** (transmit) wire and receives on an **RX** wire, plus a shared GND:

- Both sides agree on a speed, the **baud rate** (bits per second), such as 9600 or 115200.
- Each byte is framed: a start bit, 8 data bits, a stop bit ("8N1"), so 115200 baud carries about 11,520 bytes per second.
- Wiring between two devices crosses over: **TX → RX** and **RX → TX**, with GND connected, at the same voltage level (5 V vs 3.3 V matters).

On the Uno, the serial port goes through a USB-to-serial chip to your computer (and also appears on pins 0 and 1).

## Printing

```cpp
void setup() {
  Serial.begin(115200);
  Serial.println(F("Boot OK"));
}

void loop() {
  int raw = analogRead(A0);
  Serial.print(F("raw="));
  Serial.print(raw);
  Serial.print(F(" volts="));
  Serial.println(raw * 5.0 / 1023.0, 3);
  delay(500);
}
```

Set the **Serial Monitor** to the same baud rate. Printing lines like `temp:21.5,humidity:40` lets the Arduino IDE's **Serial Plotter** graph values live. Printing comma-separated values (CSV) lets you log data and analyse it in Python or a spreadsheet.

Printing is slow at low baud rates and fills a small output buffer; once it's full, `Serial.print()` waits. Print less often (or at a higher baud rate) in time-critical code.

## Receiving commands without blocking

Read whatever has arrived on each pass, collect characters into a buffer, and act on a full line:

```cpp
char line[32];
uint8_t len = 0;

void handleCommand(const char *cmd) {
  if (strcmp(cmd, "on") == 0)       { digitalWrite(13, HIGH); Serial.println(F("LED on")); }
  else if (strcmp(cmd, "off") == 0) { digitalWrite(13, LOW);  Serial.println(F("LED off")); }
  else { Serial.print(F("unknown: ")); Serial.println(cmd); }
}

void setup() {
  pinMode(13, OUTPUT);
  Serial.begin(115200);
}

void loop() {
  while (Serial.available() > 0) {
    char c = Serial.read();
    if (c == '\n' || c == '\r') {
      if (len > 0) { line[len] = '\0'; handleCommand(line); len = 0; }
    } else if (len < sizeof(line) - 1) {
      line[len++] = c;               // ignore characters beyond the buffer
    }
  }
  // other non-blocking tasks continue here
}
```

Avoid `Serial.readString()` and `parseInt()` for this: they wait for a timeout (one second by default), blocking the loop. Note the bounds check: never write past the end of a buffer, even if the sender misbehaves.

## Debugging techniques

- **Print state changes**, not every loop pass: "state WALK → WALK_ENDING at 15000 ms".
- **Debug levels:** wrap debug prints in a macro you can turn off (`#define DEBUG 1`).
- **A spare pin + LED or logic analyser:** toggle a pin at key points to see timing; cheap USB **logic analysers** show UART, I2C and SPI signals.
- **Hardware debuggers** (SWD/JTAG on Arm chips, debugWIRE on AVR) let you set breakpoints and inspect variables. Boards like the Pico, ESP32 and STM32 support this well.
- **Test logic on a PC** (lesson 6.2), where you have a real debugger.

## Common mistakes

- **Wrong baud rate**, giving garbage characters.
- **TX to TX** wiring.
- **Blocking reads** (`readString()`) freezing the device.
- **No bounds check** on received data.
- **Too much printing** changing the timing of the bug you're trying to find.

## Try it

1. Add a command `blink N` that blinks the LED N times (non-blocking is a bonus).
2. At 9600 baud, roughly how long does printing a 60-character line take?

Possible answers: 1. Check `strncmp(cmd, "blink ", 6) == 0`, read `N` with `atoi(cmd + 6)`, then set a counter that a `millis()`-based task uses to toggle the LED 2·N times. 2. 9600 baud ≈ 960 bytes/s, so 62 bytes (with CR and LF) take about 65 ms, a long time in firmware.

## Summary

- UART sends framed bytes over TX/RX at an agreed baud rate; cross TX/RX and share GND.
- `Serial.print()` is the basic debugging and data-logging tool; the Serial Plotter graphs values.
- Read input character by character into a bounded buffer and act on complete lines.
- Combine prints with pins, logic analysers, hardware debuggers and PC testing.

## Key terms

- **UART:** Asynchronous serial communication over TX and RX lines.
- **Baud rate:** The signalling speed in bits per second.
- **8N1:** 8 data bits, no parity, 1 stop bit.
- **Logic analyser:** A tool that records and decodes digital signals.
- **SWD / JTAG:** Hardware debugging interfaces.
