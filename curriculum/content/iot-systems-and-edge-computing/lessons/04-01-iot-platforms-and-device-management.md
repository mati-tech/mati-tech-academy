---
title: IoT platforms and device management
module: 4
position: 1
minutes: 30
objectives:
  - Describe IoT platform components
  - Use device shadows and twins
  - Provision and manage devices at scale
skills: [iot-architecture-connectivity, iot-security-operations]
sources:
  - title: "AWS IoT Core: Device Shadow service"
    url: https://docs.aws.amazon.com/iot/latest/developerguide/iot-device-shadows.html
  - title: "Azure IoT Hub: device twins"
    url: https://learn.microsoft.com/en-us/azure/iot-hub/iot-hub-devguide-device-twins
  - title: "ThingsBoard documentation"
    url: https://thingsboard.io/docs/
---

## Why this matters

Connecting ten devices is a prototype; managing ten thousand is a business. **IoT platforms** provide the building blocks every deployment needs: secure connectivity, device registry, provisioning, state synchronisation, rules, storage, updates and monitoring. Knowing the components helps you choose between cloud services, open-source platforms and building your own.

## Platform components

| Component | What it does |
|---|---|
| **Connectivity / broker** | MQTT/HTTP/CoAP endpoints with TLS and per-device authentication |
| **Device registry** | Identity, metadata (model, firmware, location, owner), groups and tags |
| **Provisioning** | Onboarding devices securely at manufacture or first boot (certificates, claim codes) |
| **Device state (shadow/twin)** | Desired vs reported state, synchronised when devices reconnect |
| **Rules engine** | Route and transform messages (to storage, alerts, other services) |
| **Storage and analytics** | Time-series databases, data lakes, dashboards (lesson 4.2) |
| **Device management** | OTA updates, remote configuration, commands, diagnostics, decommissioning |
| **Monitoring** | Connectivity status, health metrics, alerts on fleet problems |

Options include cloud services (AWS IoT Core, Azure IoT Hub, Yandex IoT Core in Russia), open-source platforms (ThingsBoard, Eclipse Hono/Ditto, Mainflux/Magistrala) and industrial platforms. Google retired Cloud IoT Core in 2023, a reminder to keep devices **portable** (standard MQTT and your own provisioning where possible).

## Desired and reported state

A device shadow or twin stores what the cloud **wants** (desired) and what the device **reports**. When they differ, the platform sends the **delta**; the device applies it when it next connects and reports back:

```python
desired = {"report_interval_s": 300, "led": "off", "fw": "2.4.1", "thresholds": {"temp_high": 8.0}}
reported = {"report_interval_s": 60, "led": "off", "fw": "2.3.0", "thresholds": {"temp_high": 8.0}, "battery_mv": 2950}

def delta(desired, reported):
    out = {}
    for k, v in desired.items():
        if isinstance(v, dict) and isinstance(reported.get(k), dict):
            d = delta(v, reported[k])
            if d: out[k] = d
        elif reported.get(k) != v:
            out[k] = v
    return out

d = delta(desired, reported)
print("delta sent to device:", d)
reported.update({k: v for k, v in d.items() if k != "fw"})        # config applied at once; firmware goes through OTA
print("still pending after config sync:", delta(desired, reported))
```

```text
delta sent to device: {'report_interval_s': 300, 'fw': '2.4.1'}
still pending after config sync: {'fw': '2.4.1'}
```

This pattern lets you configure **sleeping or offline devices**: the change waits in the shadow until the device wakes. Firmware changes are usually handled by a separate, staged OTA process (lesson 5.3).

## Provisioning at scale

- **Factory provisioning**: unique keys or certificates generated in a secure element or HSM at manufacture; serial and certificate registered in the platform.
- **Just-in-time / fleet provisioning**: devices present a manufacturer certificate or claim certificate on first connection and receive their operational identity.
- **Claiming**: customers link a device to their account (QR code with a claim code).
- Never ship the same password or key in every device (forbidden by laws such as the UK PSTI Act and EU Cyber Resilience Act, lesson 5.1).

## Device lifecycle

Manufacture → provisioning → deployment and activation → operation (monitoring, configuration, updates) → maintenance and replacement → **decommissioning** (revoke credentials, wipe data, remove from registry). Many incidents come from devices that were forgotten rather than retired.

## Common mistakes

- **Shared credentials** across devices.
- **No way to configure offline devices.**
- **Platform lock-in** without an exit plan.
- **No decommissioning process.**
- **Missing metadata** (location, firmware version), making fleet troubleshooting impossible.

## Try it

A company sells smart thermostats to consumers. Describe how a new thermostat gets from the factory to a customer's account.

Possible answer: at manufacture, the device generates a key pair in its secure element and receives a device certificate signed by the company's manufacturing CA; serial number and certificate are registered. The customer installs the app, scans a QR code (claim code), and provisions Wi-Fi via BLE (or Matter commissioning); the device connects with its certificate, and the platform links it to the customer's account after verifying the claim; the shadow is initialised with default settings; firmware is checked and updated if needed.

## Summary

- IoT platforms provide connectivity, registry, provisioning, state sync, rules, storage, device management and monitoring.
- Device shadows/twins hold desired and reported state; deltas configure devices when they reconnect.
- Provision unique identities at scale, manage the full lifecycle including decommissioning, and avoid lock-in.

## Key terms

- **Device registry:** The database of devices and their metadata.
- **Device shadow / twin:** Cloud-side record of desired and reported device state.
- **Provisioning:** Giving a device its identity and configuration.
- **Claim code:** A code linking a device to an owner's account.
- **Decommissioning:** Retiring a device and revoking its credentials.
