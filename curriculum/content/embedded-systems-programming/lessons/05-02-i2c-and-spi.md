---
title: I2C and SPI
module: 5
position: 2
minutes: 30
objectives:
  - Explain how the I2C and SPI buses work and how they differ
  - Wire and scan I2C devices
  - Read registers from an I2C sensor
  - Choose between libraries and register-level drivers
skills: [embedded-communication]
sources:
  - title: "Arduino: Wire library (I2C)"
    url: https://docs.arduino.cc/language-reference/en/functions/communication/wire/
  - title: "Arduino: SPI library"
    url: https://docs.arduino.cc/language-reference/en/functions/communication/SPI/
  - title: "Bosch Sensortec: BME280 datasheet"
    url: https://www.bosch-sensortec.com/products/environmental-sensors/humidity-sensors-bme280/
---

## Why this matters

Most modern sensors, displays and memory chips don't produce a simple voltage: they talk over a **bus**. Temperature and pressure sensors, accelerometers, OLED displays, SD cards and real-time clocks use I2C or SPI. Knowing how these buses work lets you wire them correctly, read datasheets, and debug the classic "sensor not found" problem.

## I2C

**I2C** (Inter-Integrated Circuit, also "TWI") uses two wires shared by many devices:

- **SDA** (data) and **SCL** (clock), plus GND and power. On the Uno: **SDA = A4, SCL = A5** (also on the dedicated pins near AREF).
- Both lines need **pull-up resistors** (typically 4.7 kΩ to the supply); most breakout modules include them.
- Each device has a **7-bit address**, such as 0x76 or 0x77 for a BME280 environmental sensor, often selectable with a jumper.
- The microcontroller is the **controller** (formerly "master") and starts every transaction; sensors are **targets** ("slaves").
- Typical speeds: 100 kHz (standard) or 400 kHz (fast mode).

A scanner finds what's connected:

```cpp
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin();
  for (uint8_t addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {      // 0 means the device acknowledged
      Serial.print(F("Found device at 0x"));
      Serial.println(addr, HEX);
    }
  }
}

void loop() {}
```

## Reading a register

Sensors expose **registers** (lesson 2.3) inside the chip. To read one: write the register number, then request bytes. The BME280 has a chip-ID register at 0xD0 that always contains 0x60, a perfect first test:

```cpp
#include <Wire.h>

const uint8_t BME280_ADDR = 0x76;

int readRegister(uint8_t addr, uint8_t reg) {
  Wire.beginTransmission(addr);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return -1;   // false: keep the bus for the read
  if (Wire.requestFrom(addr, (uint8_t)1) != 1) return -1;
  return Wire.read();
}

void setup() {
  Serial.begin(115200);
  Wire.begin();
  int id = readRegister(BME280_ADDR, 0xD0);
  Serial.print(F("Chip ID: 0x"));
  Serial.println(id, HEX);                           // expect 60 for a BME280
}

void loop() {}
```

Reading temperature properly involves configuring the sensor and applying calibration values from its datasheet, which is why most people use a tested **library** (such as Adafruit's or SparkFun's BME280 libraries). Reading the chip ID yourself proves the wiring and teaches the protocol; the library does the rest.

## SPI

**SPI** (Serial Peripheral Interface) uses separate lines for each direction plus a select line per device:

- **SCK** (clock), **MOSI/COPI** (controller out), **MISO/CIPO** (controller in), and **CS/SS** (chip select, one per device, active-low). On the Uno: SCK = 13, MOSI = 11, MISO = 12; CS on any pin.
- Full-duplex and fast (several MHz or more); used by SD cards, displays and fast ADCs.
- No addresses: you pull a device's CS LOW to talk to it.
- Devices use different **modes** (clock polarity and phase) and bit orders; the datasheet tells you.

```cpp
#include <SPI.h>
const int CS = 10;

uint8_t spiReadRegister(uint8_t reg) {
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(CS, LOW);
  SPI.transfer(reg | 0x80);        // many sensors use bit 7 = 1 to mean "read"
  uint8_t value = SPI.transfer(0x00);
  digitalWrite(CS, HIGH);
  SPI.endTransaction();
  return value;
}
```

## I2C or SPI?

| | I2C | SPI |
| --- | --- | --- |
| Wires | 2 (shared) | 3 shared + 1 CS per device |
| Speed | 100–400 kHz typical | MHz range |
| Addressing | 7-bit addresses | Chip-select lines |
| Distance | Short (on a board, tens of cm) | Short |
| Good for | Many slow sensors on few pins | Fast data: displays, SD cards |

## Common mistakes

- **SDA and SCL swapped**, or missing pull-ups: the scanner finds nothing.
- **Wrong address** (0x76 vs 0x77): check the module or scan.
- **5 V controller with a 3.3 V-only sensor** without level shifting.
- **Two devices with the same I2C address** on one bus.
- **Forgetting to release CS** on SPI, so the next device talks over it.

## Try it

1. The scanner prints nothing. List four things to check.
2. Read the BME280's chip ID and explain each `Wire` call in your own words.

Possible answers: 1. Power and GND connected; SDA to A4 and SCL to A5 (not swapped); pull-up resistors present (on the module or added); the module's voltage matches (or a level shifter is used); also try both addresses and check solder joints. 2. `beginTransmission` addresses the device for writing; `write(0xD0)` selects the register; `endTransmission(false)` sends that without releasing the bus; `requestFrom` asks for 1 byte; `read()` returns it (0x60).

## Summary

- I2C: two shared wires (SDA, SCL) with pull-ups and 7-bit addresses; scan to find devices.
- Read sensor registers by writing a register number, then requesting bytes.
- SPI: clock, two data lines and a chip select per device; faster, more pins.
- Use libraries for complex sensors, but understand the protocol for debugging.

## Key terms

- **Bus:** Shared wires connecting several devices.
- **I2C:** A two-wire addressed bus (SDA, SCL).
- **SPI:** A fast serial bus with clock, data in, data out and chip select.
- **Pull-up resistor:** Needed on I2C lines because devices only pull them low.
- **Chip select:** The line that activates one SPI device.
- **Controller / target:** The device that starts transactions / the device that responds.
