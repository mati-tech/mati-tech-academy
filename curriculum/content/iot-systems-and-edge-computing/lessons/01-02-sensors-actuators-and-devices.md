---
title: Sensors, actuators and devices
module: 1
position: 2
minutes: 30
objectives:
  - Choose sensors and actuators
  - Compare microcontrollers and single-board computers
  - Handle signals, sampling and calibration
skills: [iot-architecture-connectivity]
sources:
  - title: "Espressif ESP32 documentation"
    url: https://docs.espressif.com/projects/esp-idf/en/stable/esp32/
  - title: "Raspberry Pi documentation"
    url: https://www.raspberrypi.com/documentation/
  - title: "Wikipedia: Nyquist–Shannon sampling theorem"
    url: https://en.wikipedia.org/wiki/Nyquist%E2%80%93Shannon_sampling_theorem
---

## Why this matters

The quality of an IoT system can't exceed the quality of its measurements. A cheap sensor that drifts, a sampling rate that misses events, or a microcontroller that can't run TLS will limit everything built on top. Choosing hardware well is about matching accuracy, power, cost and interfaces to the use case.

## Sensors and actuators

| Measure | Common sensors | Interface |
|---|---|---|
| Temperature, humidity | Thermistor, DS18B20, SHT4x, BME280 (with pressure) | Analog, 1-Wire, I²C |
| Motion, vibration | Accelerometer/IMU (MPU-6050, LIS3DH), PIR | I²C, SPI, digital |
| Distance, presence | Ultrasonic, time-of-flight (VL53L1X), radar (mmWave) | I²C, UART |
| Air quality | CO₂ (NDIR SCD4x), particulates (PMS5003), VOC | I²C, UART |
| Electrical | Current transformers, energy meter ICs | Analog, SPI, Modbus |
| Location | GNSS (GPS/GLONASS/Galileo) | UART |
| Light, sound, image | Photodiodes, MEMS microphones, cameras | Analog, I²S, MIPI |

**Actuators**: relays, solid-state relays, motors and drivers, servos, valves, LEDs and displays, buzzers. Actuators controlling physical processes need **safe states** (what happens on power loss or lost connection?).

Key datasheet figures: **range**, **accuracy** (closeness to truth) vs **resolution** (smallest step) vs **precision** (repeatability), **drift** over time, response time, operating temperature, supply current in active and sleep modes, interface.

## Microcontrollers vs single-board computers

| | Microcontroller (MCU) | Single-board computer (SBC) |
|---|---|---|
| Examples | ESP32-C6, nRF52840/nRF54, STM32, RP2040/RP2350 | Raspberry Pi 5, BeagleBone, industrial edge PCs |
| OS | Bare metal, FreeRTOS, Zephyr | Linux |
| Power | µA in sleep, mA active | Watts |
| Boot time | Milliseconds | Seconds |
| Typical role | Sensor nodes, battery devices, real-time control | Gateways, edge processing, cameras, ML |
| Security features | Secure boot, flash encryption, hardware crypto (model-dependent) | TPM/secure elements on industrial boards |

Many systems combine both: MCU nodes report to an SBC gateway.

## Sampling and signal quality

- **Sampling rate**: to capture a signal's frequency content you must sample at more than twice its highest frequency (Nyquist). Temperature changes slowly (one sample a minute is plenty); machine vibration needs kHz.
- **Filtering**: averaging or median filters remove noise; anti-aliasing filters before sampling avoid false frequencies.
- **Calibration**: compare against a reference and correct offset and gain.

```python
import numpy as np

rng = np.random.default_rng(4)
true_temp = np.array([2.0, 4.0, 6.0, 8.0, 10.0, 25.0])                   # reference thermometer, °C
raw = 1.03 * true_temp + 0.65 + rng.normal(0, 0.05, true_temp.size)      # this sensor reads slightly high
gain, offset = np.polyfit(raw, true_temp, 1)                              # two-point (here multi-point) calibration
print(f"calibration: true = {gain:.4f} x raw {offset:+.3f}")
for r, t in zip(raw, true_temp):
    print(f"raw {r:6.2f} -> corrected {gain * r + offset:6.2f}  (reference {t:5.1f})")

# Noise reduction: median of 5 readings rejects a spike that a mean would not
readings = np.array([5.1, 5.0, 5.2, 48.7, 5.1])                           # one glitch from a loose connector
print(f"\nmean {readings.mean():.2f} °C vs median {np.median(readings):.2f} °C")
```

```text
calibration: true = 0.9711 x raw -0.632
raw   2.68 -> corrected   1.97  (reference   2.0)
raw   4.76 -> corrected   3.99  (reference   4.0)
raw   6.91 -> corrected   6.08  (reference   6.0)
raw   8.92 -> corrected   8.03  (reference   8.0)
raw  10.87 -> corrected   9.92  (reference  10.0)
raw  26.40 -> corrected  25.00  (reference  25.0)

mean 13.82 °C vs median 5.10 °C
```

## Common mistakes

- **Confusing resolution with accuracy** (a 0.01 °C display doesn't mean 0.01 °C accuracy).
- **Sampling far too often**, wasting power and bandwidth, or too rarely, missing events.
- **No calibration** or calibration only at one temperature.
- **Ignoring sleep current** when choosing parts.
- **Actuators without a safe state** on failure.

## Try it

Choose hardware for (a) a battery soil-moisture sensor reporting every 30 minutes and (b) a gateway collecting data from 50 such sensors and running local rules.

Possible answer: (a) a low-power MCU with a LoRa radio (for example an STM32WL or nRF-based module with a LoRa transceiver) and a capacitive soil-moisture probe, sleeping between readings, powered by a lithium primary cell, sampling once per report with a median of a few readings; (b) a Linux SBC or industrial edge gateway with a LoRaWAN concentrator, Ethernet or LTE backhaul, a local MQTT broker and rules engine, buffering data during outages and receiving signed updates.

## Summary

- Choose sensors by range, accuracy, resolution, drift, power and interface; give actuators safe failure states.
- MCUs suit low-power sensor nodes and real-time control; SBCs suit gateways and heavier edge processing.
- Sample at rates matched to the signal, filter noise (medians reject spikes) and calibrate against references.

## Key terms

- **Sensor / actuator:** Measures the physical world / acts on it.
- **Accuracy / resolution / precision:** Closeness to truth / smallest step / repeatability.
- **Microcontroller (MCU):** A low-power chip with CPU, memory and peripherals.
- **Sampling rate:** How often a signal is measured.
- **Calibration:** Correcting a sensor against a reference.
