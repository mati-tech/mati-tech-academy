---
title: Power and energy budgets
module: 1
position: 3
minutes: 30
objectives:
  - Estimate battery life from duty cycles
  - Use sleep modes
  - Choose power sources and energy harvesting
skills: [iot-architecture-connectivity]
sources:
  - title: "Nordic Semiconductor: Online Power Profiler"
    url: https://devzone.nordicsemi.com/power/w/opp
  - title: "Espressif: ESP32 sleep modes"
    url: https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/system/sleep_modes.html
  - title: "Wikipedia: Energy harvesting"
    url: https://en.wikipedia.org/wiki/Energy_harvesting
---

## Why this matters

For battery-powered devices, the energy budget decides whether the product works: a meter that needs new batteries every year instead of every ten years may be commercially impossible (a technician visit costs far more than the device). Battery life comes from a simple calculation, and it's usually dominated by what the device does while it's supposedly idle.

## Duty cycles

A typical sensor node spends most of its time asleep and wakes briefly to measure and transmit. Average current is the time-weighted average of each state:

```python
def battery_life(states, capacity_mah, period_s, derate=0.8):
    """states: list of (name, current_mA, duration_s) per cycle; the rest of the period is sleep."""
    active = sum(d for _, _, d in states)
    sleep_current = dict((n, c) for n, c, _ in states).get("sleep", 0)
    charge = sum(c * d for n, c, d in states if n != "sleep") + sleep_current * (period_s - active)   # mA·s per cycle
    avg_ma = charge / period_s
    hours = capacity_mah * derate / avg_ma
    return avg_ma, hours / 24 / 365

cases = {
    "LoRa node, report every 15 min, good sleep": ([("wake+measure", 5, 0.05), ("radio TX", 45, 0.4), ("RX windows", 12, 0.2), ("sleep", 0.002, 0)], 900),
    "same node, sleep current 0.2 mA (bad design)": ([("wake+measure", 5, 0.05), ("radio TX", 45, 0.4), ("RX windows", 12, 0.2), ("sleep", 0.2, 0)], 900),
    "Wi-Fi node, report every 15 min": ([("boot+measure", 30, 0.3), ("Wi-Fi connect+TLS+send", 120, 2.5), ("sleep", 0.01, 0)], 900),
    "Wi-Fi node, report every minute": ([("boot+measure", 30, 0.3), ("Wi-Fi connect+TLS+send", 120, 2.5), ("sleep", 0.01, 0)], 60),
}
print(f"{'design':48} {'avg current':>12} {'2 x AA (2600 mAh)':>18}")
for name, (states, period) in cases.items():
    avg, years = battery_life(states, 2600, period)
    life = f"{years:.1f} years" if years >= 1 else f"{years * 365:.0f} days"
    print(f"{name:48} {avg * 1000:9.1f} µA {life:>18}")
```

```text
design                                            avg current  2 x AA (2600 mAh)
LoRa node, report every 15 min, good sleep            24.9 µA          9.5 years
same node, sleep current 0.2 mA (bad design)         222.8 µA          1.1 years
Wi-Fi node, report every 15 min                      353.3 µA           245 days
Wi-Fi node, report every minute                     5159.5 µA            17 days
```

Observations: with a good design the radio dominates; a sloppy **sleep current** of 0.2 mA (a forgotten LED, a sensor left powered, a voltage regulator with high quiescent current) cuts battery life several times over; Wi-Fi's connection and TLS handshake are expensive, and reporting frequency multiplies everything. The 0.8 **derating** accounts for temperature, self-discharge and cut-off voltage; real batteries in the cold deliver much less.

## Reducing energy

- **Sleep deeply** (MCU deep sleep in µA or less), power sensors only when measuring (switch them via a GPIO or load switch).
- **Send less, less often**: report on change or thresholds, batch readings, compress payloads (lesson 3.2).
- **Choose efficient radios and protocols**: LoRaWAN, NB-IoT/LTE-M with PSM and eDRX power-saving modes, BLE; keep TLS sessions or use session resumption.
- **Minimise wake time**: fast boot, no busy waiting, efficient code.
- **Measure** with a power profiler (Nordic PPK2, Joulescope, Otii) rather than trusting datasheets alone.

## Power sources

| Source | Notes |
|---|---|
| Lithium primary (Li-SOCl₂ bobbin cells) | Very low self-discharge, 10–20 years for meters; can't deliver high pulses without a capacitor |
| Alkaline AA/AAA | Cheap, poor in cold, higher self-discharge |
| Li-ion/LiPo rechargeable | For devices that can be charged (wearables, trackers) |
| Mains / PoE | Gateways, cameras, building systems |
| Energy harvesting | Solar (with supercapacitor or battery), vibration, thermoelectric, RF; works for low duty cycles if sized for the worst season |

For solar, size the panel and storage for **winter** (short days, low sun angle; at high latitudes such as Moscow, December irradiation is a small fraction of June's) and for several cloudy days in a row.

## Common mistakes

- **Ignoring sleep current** and leakage.
- **Datasheet-only estimates** without measuring the real board.
- **Reporting far more often than needed.**
- **Forgetting temperature effects** on batteries.
- **Solar sized for summer.**

## Try it

A node draws 0.003 mA asleep and spends 1 second per hour transmitting at 40 mA. Estimate battery life on a 2,600 mAh battery with 0.8 derating.

Possible answer: per hour, charge = 40 mA × 1 s + 0.003 mA × 3,599 s ≈ 40 + 10.8 = 50.8 mA·s, so average current ≈ 50.8 / 3,600 ≈ 0.0141 mA (14 µA). Life ≈ 2,600 × 0.8 / 0.0141 ≈ 147,000 hours ≈ 16.8 years; in practice the battery's own self-discharge and shelf life (often 10–15 years) become the limit.

## Summary

- Battery life = usable capacity ÷ average current, where average current is weighted by time in each state.
- Sleep current, radio choice, connection overhead and reporting frequency dominate; measure with power profilers.
- Choose power sources (primary lithium, rechargeable, mains, harvesting) for the lifetime and environment, sizing solar for winter.

## Key terms

- **Duty cycle:** The fraction of time a device is active.
- **Average current:** Time-weighted current over a cycle.
- **Sleep (quiescent) current:** Current drawn while idle.
- **Derating:** Reducing nominal capacity for real conditions.
- **Energy harvesting:** Collecting energy from the environment.
- **PSM / eDRX:** Power-saving modes in NB-IoT and LTE-M.
