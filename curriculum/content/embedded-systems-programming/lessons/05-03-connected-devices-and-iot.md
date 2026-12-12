---
title: Connected devices and IoT
module: 5
position: 3
minutes: 25
objectives:
  - Connect an ESP32 to Wi-Fi
  - Explain the MQTT publish/subscribe model
  - Send sensor data to an MQTT broker
  - Apply basic IoT security practices
skills: [embedded-communication, embedded-reliability-testing]
sources:
  - title: "Espressif: Arduino core for ESP32"
    url: https://docs.espressif.com/projects/arduino-esp32/en/latest/
  - title: "MQTT.org: MQTT specification"
    url: https://mqtt.org/mqtt-specification/
  - title: "OWASP: Internet of Things Top 10"
    url: https://owasp.org/www-project-internet-of-things/
---

## Why this matters

A sensor that can report to a server, or a device you can control from your phone, is far more useful than an isolated one. That's the **Internet of Things (IoT)**. It's also where many devices become security risks: default passwords, unencrypted traffic and no updates have turned millions of cameras and routers into botnets.

## Wi-Fi on an ESP32

The Uno has no networking; boards with the **ESP32** (or a Pico W) do. With the ESP32 Arduino core installed in the IDE:

```cpp
#include <WiFi.h>
#include "secrets.h"            // defines WIFI_SSID and WIFI_PASS; not committed to Git

void connectWiFi() {
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  unsigned long start = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - start < 15000) {
    delay(250);                 // acceptable during start-up
  }
  if (WiFi.status() == WL_CONNECTED) {
    Serial.print(F("IP: "));
    Serial.println(WiFi.localIP());
  } else {
    Serial.println(F("Wi-Fi failed; will retry"));
  }
}
```

Networks drop: check `WiFi.status()` in `loop()` and reconnect, with a delay between attempts. ESP32 pins are **3.3 V**.

## MQTT

**MQTT** is a lightweight **publish/subscribe** protocol designed for devices:

- A **broker** (server, such as Mosquitto, or a cloud IoT service) receives and forwards messages.
- Devices **publish** messages to **topics**, such as `home/kitchen/temperature`.
- Other clients **subscribe** to topics (wildcards: `home/+/temperature`, `home/#`) and receive matching messages.
- **QoS** levels: 0 (at most once), 1 (at least once), 2 (exactly once).
- **Retained** messages give new subscribers the last value; a **last will** message announces when a device disconnects unexpectedly.

Publishing a reading with the popular PubSubClient library (simplified):

```cpp
#include <WiFi.h>
#include <PubSubClient.h>

WiFiClient net;                       // use WiFiClientSecure for TLS in real deployments
PubSubClient mqtt(net);

void publishTemperature(float celsius) {
  char payload[16];
  snprintf(payload, sizeof(payload), "%.1f", celsius);
  mqtt.publish("home/kitchen/temperature", payload, true);   // retained
}

// in setup(): mqtt.setServer("broker.example.local", 1883);
// in loop():  if (!mqtt.connected()) reconnect(); mqtt.loop();  then publish every 30 s with millis()
```

On a computer, `mosquitto_sub -h broker.example.local -t 'home/#' -v` shows messages as they arrive.

## IoT security basics

- **No default or hard-coded shared passwords;** unique credentials per device.
- **Encrypt traffic:** MQTT over TLS (usually port 8883) or HTTPS. Plain MQTT on port 1883 is only for isolated lab networks.
- **Authenticate devices** (username/password per device, or client certificates) and restrict which topics each may use.
- **Keep secrets out of Git** (a `secrets.h` in `.gitignore`), and enable flash encryption and secure boot on chips that support them for products.
- **Update securely:** plan for over-the-air (OTA) updates that are signed.
- **Minimise:** disable services you don't need, and put IoT devices on a separate network (Network Security course).
- **Respect privacy:** sensors in homes and workplaces can reveal a lot; collect only what you need.

## Common mistakes

- **Blocking reconnect loops** that freeze the device when Wi-Fi is down.
- **Plain-text MQTT over the internet.**
- **Wi-Fi passwords committed** to public repositories.
- **Publishing too often**, wasting power and broker capacity.

## Try it

Design the topics and messages for a greenhouse with two temperature sensors, a soil moisture sensor and a remotely controlled water valve.

Possible answer: publish `greenhouse/temp/1`, `greenhouse/temp/2` and `greenhouse/soil/moisture` every minute (retained, QoS 0 or 1); the device subscribes to `greenhouse/valve/set` (payload `open`/`close`) and publishes the actual state to `greenhouse/valve/state` (retained); a last-will message `offline` on `greenhouse/status`. Use TLS, a unique device login allowed only on `greenhouse/#`, and a safety rule in firmware (close the valve after a maximum time even if no command arrives).

## Summary

- ESP32 and Pico W boards add Wi-Fi; reconnect without blocking.
- MQTT: devices publish to topics on a broker; clients subscribe; QoS, retained and last-will messages.
- Secure IoT: unique credentials, TLS, per-device permissions, no secrets in Git, signed updates, separate networks.

## Key terms

- **IoT:** Internet of Things: networked physical devices.
- **MQTT:** A lightweight publish/subscribe messaging protocol.
- **Broker:** The server that routes MQTT messages.
- **Topic:** A hierarchical name messages are published to.
- **OTA update:** Updating firmware over the network.
