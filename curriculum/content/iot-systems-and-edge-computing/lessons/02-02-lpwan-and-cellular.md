---
title: LPWAN and cellular
module: 2
position: 2
minutes: 35
objectives:
  - Explain LoRaWAN, NB-IoT and LTE-M
  - Calculate airtime and duty-cycle limits
  - Choose long-range connectivity
skills: [iot-architecture-connectivity]
sources:
  - title: "Wikipedia: LoRa (modulation and airtime)"
    url: https://en.wikipedia.org/wiki/LoRa
  - title: "The Things Network: LoRaWAN documentation"
    url: https://www.thethingsnetwork.org/docs/lorawan/
  - title: "GSMA: Mobile IoT (NB-IoT and LTE-M)"
    url: https://www.gsma.com/solutions-and-impact/technologies/internet-of-things/mobile-iot/
---

## Why this matters

Meters in basements, sensors across fields, trackers on pallets: many IoT devices are far from Wi-Fi and must run for years on batteries. **Low-power wide-area networks** (LPWAN) send small amounts of data over kilometres with tiny energy use. Choosing between LoRaWAN, NB-IoT, LTE-M and others affects cost, coverage, latency and what data you can send.

## The options

| | LoRaWAN | NB-IoT | LTE-M (Cat-M1) | 4G/5G (Cat-1, RedCap) |
|---|---|---|---|---|
| Spectrum | Unlicensed (868 MHz EU/RU, 915 MHz US) | Licensed (mobile operators) | Licensed | Licensed |
| Range | 2–5 km urban, 15+ km rural | Very good indoor/underground | Good | Good |
| Data rate | 0.3–50 kbit/s | ~tens of kbit/s | Up to ~1 Mbit/s | Higher |
| Mobility | Limited | Poor (no handover in many networks) | Yes (handover, voice possible) | Yes |
| Power | Very low | Very low (PSM, eDRX) | Low | Higher |
| Network | Your own gateways or operators / community (The Things Network) | Operator subscription | Operator subscription | Operator subscription |
| Best for | Private campuses, agriculture, metering with own infrastructure | Static meters, deep indoor | Trackers, wearables, firmware updates | Video, gateways, higher data |

Others: **Sigfox** (ultra-narrowband; the original operator went through insolvency in 2022, a warning about lifetime risk), **Wi-SUN** (utility meshes), **satellite IoT** for remote areas.

## LoRaWAN essentials

- **Devices** send to any **gateways** in range; gateways forward to a **network server**, which de-duplicates, handles security and passes data to **application servers**.
- **Spreading factor** (SF7–SF12) trades data rate for range: higher SF reaches farther but takes much longer on air. **Adaptive data rate** (ADR) lowers SF for devices with good signal.
- Classes: **A** (device-initiated, two short receive windows after each uplink; lowest power), **B** (scheduled receive slots), **C** (always listening; mains power).
- Security: AES-128 with separate network and application session keys; join via **OTAA** (preferred) rather than fixed ABP keys.

## Airtime and duty cycle

In the EU868 band (also used in Russia within national rules), most sub-bands limit transmitters to a **1% duty cycle**, and networks like The Things Network add a fair-use policy (30 seconds of uplink airtime per device per day). Airtime depends heavily on the spreading factor:

```python
import math

def lora_airtime_ms(payload_bytes, sf, bw_hz=125_000, cr=1, preamble=8, header=True, crc=True):
    """Semtech LoRa time-on-air formula; LoRaWAN adds 13 bytes of MAC overhead to the application payload."""
    pl = payload_bytes + 13
    t_sym = (2 ** sf) / bw_hz * 1000
    de = 1 if (sf >= 11 and bw_hz == 125_000) else 0              # low data rate optimisation
    ih = 0 if header else 1
    n = 8 + max(math.ceil((8 * pl - 4 * sf + 28 + 16 * crc - 20 * ih) / (4 * (sf - 2 * de))) * (cr + 4), 0)
    return (preamble + 4.25) * t_sym + n * t_sym

payload = 12                                                       # e.g. temperature, humidity, battery, counters
print(f"{'SF':>3} {'airtime':>9} {'max msgs/hour at 1%':>20} {'msgs/day within 30 s fair use':>30}")
for sf in range(7, 13):
    t = lora_airtime_ms(payload, sf)
    print(f"{sf:>3} {t:7.1f} ms {int(36_000 / t):>20} {int(30_000 / t):>30}")
```

```text
 SF   airtime  max msgs/hour at 1%  msgs/day within 30 s fair use
  7    61.7 ms                  583                            486
  8   113.2 ms                  318                            265
  9   205.8 ms                  174                            145
 10   411.6 ms                   87                             72
 11   823.3 ms                   43                             36
 12  1482.8 ms                   24                             20
```

A 12-byte message takes about 60 ms at SF7 but over 1.4 seconds at SF12: a far-away device at SF12 can send only about 20 such messages a day under the fair-use policy. That's why LoRaWAN payloads are **binary and compact** (lesson 2.3) and why you report only what's needed.

## NB-IoT and LTE-M

Cellular LPWAN uses existing operator networks (no gateways to install), with SIM/eSIM management and roaming agreements. **PSM** (power saving mode) lets devices sleep for hours or days while staying registered; **eDRX** extends paging cycles. LTE-M supports mobility and higher throughput (useful for firmware updates); NB-IoT excels at deep indoor coverage for static devices. Check **coverage maps and roaming** in every country of deployment, and the operator's plans for network lifetime (2G/3G shutdowns stranded many older devices).

## Choosing

Consider: coverage where devices actually are, data volume and frequency, downlink needs (commands, updates), mobility, battery life target, cost per device per year (subscription vs own gateways), lifetime of the network and vendor, and regulatory rules on frequencies.

## Common mistakes

- **Sending JSON over LoRaWAN**, wasting airtime.
- **Ignoring duty-cycle and fair-use limits.**
- **Choosing NB-IoT for moving assets** where handover isn't supported.
- **Trusting coverage maps** without field tests.
- **Ignoring network sunset risk** for long-lived devices.

## Try it

Water meters in apartment basements send a 10-byte reading once a day for 12 years in a city with good mobile coverage. LoRaWAN or NB-IoT?

Possible answer: NB-IoT is attractive for deep indoor coverage without installing gateways, with PSM giving long battery life and operator management; LoRaWAN also works if the utility deploys or rents gateways (lower per-device subscription costs, but infrastructure to maintain). Decide with field tests in sample basements, total cost over 12 years (subscriptions vs gateways), operator commitment to the network lifetime, and downlink needs.

## Summary

- LoRaWAN (unlicensed, own or community gateways), NB-IoT and LTE-M (operator networks) are the main LPWAN options; choose by coverage, data, mobility, power and cost.
- In LoRaWAN, spreading factor trades range for airtime; duty-cycle and fair-use rules limit messages, so keep payloads small.
- Field-test coverage and plan for network and vendor lifetimes.

## Key terms

- **LPWAN:** Low-power wide-area network.
- **Spreading factor (SF):** LoRa setting trading data rate for range.
- **Duty cycle (regulatory):** Maximum share of time a device may transmit.
- **OTAA / ABP:** Over-the-air activation / activation by personalisation in LoRaWAN.
- **PSM / eDRX:** Cellular power-saving features.
- **Network sunset:** Retirement of a network technology.
