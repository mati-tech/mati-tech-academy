---
title: Automotive cybersecurity
module: 4
position: 3
minutes: 45
objectives:
  - Perform threat analysis with ISO/SAE 21434
  - Secure in-vehicle communication
  - Meet UN R155 requirements
skills: [automotive-safety-security]
sources:
  - title: "ISO/SAE 21434:2021: Road vehicles, cybersecurity engineering"
    url: https://www.iso.org/standard/70918.html
  - title: "Miller and Valasek: Remote exploitation of an unaltered passenger vehicle (2015)"
    url: https://illmatics.com/Remote%20Car%20Hacking.pdf
  - title: "UK Vehicle Certification Agency: Cyber security and software updating (UN R155 and R156)"
    url: https://www.vehicle-certification-agency.gov.uk/connected-and-automated-vehicles/cyber-security-and-software-updating/
---

## Why this matters

Connected cars have cellular modems, Wi-Fi, Bluetooth, apps, charging interfaces and OTA updates, and every connection is a potential attack path. In 2015, Charlie Miller and Chris Valasek showed they could remotely reach a Jeep Cherokee's infotainment unit over the cellular network, pivot to its CAN bus and control steering and brakes in some conditions, leading to a recall of 1.4 million vehicles. Since then, cybersecurity has become a regulatory requirement: **UN Regulation No. 155** requires carmakers to have a certified **cybersecurity management system** for type approval in the EU, Japan, Korea and other UNECE markets (for all new vehicles in the EU from July 2024), and **ISO/SAE 21434** defines the engineering process.

## ISO/SAE 21434 in brief

- **Organisational**: cybersecurity management, policies, competence, supplier management, incident response, vulnerability management over the vehicle's life.
- **Concept**: **TARA** (threat analysis and risk assessment): assets and their properties (confidentiality, integrity, availability), damage scenarios and impact (safety, financial, operational, privacy), threat scenarios, attack paths, **attack feasibility**, risk, and treatment (avoid, reduce, share, retain), leading to **cybersecurity goals** and **claims**.
- **Development**: security requirements, secure design, implementation, verification (penetration testing, fuzzing).
- **Post-development**: monitoring, vulnerability handling, updates, end of support.

## Securing messages with SecOC

Because CAN has no authentication, any compromised ECU can send forged brake or steering messages. **AUTOSAR SecOC** adds a truncated **MAC** (message authentication code, usually AES-CMAC) and a **freshness value** (counter or time) to protected messages; receivers verify both, rejecting forged, altered and replayed messages. The example implements the idea with AES-CMAC:

```python
from cryptography.hazmat.primitives.cmac import CMAC
from cryptography.hazmat.primitives.ciphers import algorithms
key = bytes.fromhex("2b7e151628aed2a6abf7158809cf4f3c")        # example key; real keys are provisioned per ECU and stored in an HSM
def mac(can_id, payload, fresh, length=3):
    c = CMAC(algorithms.AES(key)); c.update(can_id.to_bytes(2, "big") + payload + fresh.to_bytes(4, "big"))
    return c.finalize()[:length]                                  # truncated MAC (24 bits) to fit the CAN payload
def send(can_id, payload, fresh):
    return payload + bytes([fresh & 0xFF]) + mac(can_id, payload, fresh)   # data + truncated freshness + MAC
class Receiver:
    def __init__(self): self.last = 0
    def accept(self, can_id, frame):
        payload, fv_low, tag = frame[:-4], frame[-4], frame[-3:]
        fresh = (self.last & ~0xFF) | fv_low
        if fresh <= self.last: fresh += 0x100                     # rebuild the full counter from its low byte
        if mac(can_id, payload, fresh) != tag: return "REJECTED (MAC or freshness invalid)"
        self.last = fresh; return f"accepted, counter {fresh}"
rx = Receiver()
brake = bytes([0x01, 0xF4])                                       # brake pressure request
f1 = send(0x0B0, brake, 1); f2 = send(0x0B0, brake, 2)
print("genuine frame 1:       ", f1.hex(" "), "->", rx.accept(0x0B0, f1))
print("genuine frame 2:       ", f2.hex(" "), "->", rx.accept(0x0B0, f2))
print("replay of frame 1:     ", f1.hex(" "), "->", rx.accept(0x0B0, f1))
forged = bytes([0x03, 0xE8]) + f2[2:]                             # attacker changes the pressure value, keeps the old tag
print("tampered payload:      ", forged.hex(" "), "->", rx.accept(0x0B0, forged))
f3 = send(0x0B0, brake, 3)
print("genuine frame 3:       ", f3.hex(" "), "->", rx.accept(0x0B0, f3))
print(f"chance of guessing a 24-bit MAC: 1 in {2 ** 24:,}; at 100 frames/s that's about {2 ** 24 / 100 / 86400:.1f} days of attempts per success")
```

```text
genuine frame 1:        01 f4 01 c3 45 df -> accepted, counter 1
genuine frame 2:        01 f4 02 c5 02 c9 -> accepted, counter 2
replay of frame 1:      01 f4 01 c3 45 df -> REJECTED (MAC or freshness invalid)
tampered payload:       03 e8 02 c5 02 c9 -> REJECTED (MAC or freshness invalid)
genuine frame 3:        01 f4 03 b4 ae 46 -> accepted, counter 3
chance of guessing a 24-bit MAC: 1 in 16,777,216; at 100 frames/s that's about 1.9 days of attempts per success
```

Genuine frames with increasing counters are accepted; a replayed frame fails because its freshness value is old, and a modified payload fails because the MAC no longer matches. Truncating the MAC to fit CAN's small payload trades strength for space: a 24-bit tag can be guessed by brute force eventually, so receivers also count verification failures and react (log, alert, enter a degraded mode), and keys must be protected in a **hardware security module (HSM)**. CAN FD and Ethernet allow longer MACs; Ethernet can use MACsec or TLS.

## Defence in depth

- Segment networks with a **central gateway** and firewall; separate infotainment from safety domains.
- **Secure boot** and signed software for every ECU; **secure diagnostics** (lesson 2.3) and **secure OTA** (lesson 5.3).
- HSMs for keys; per-vehicle, per-ECU keys; no shared secrets across a fleet.
- **Intrusion detection** on CAN and Ethernet (unexpected IDs, rates, payloads) feeding a **vehicle security operations centre**.
- Minimal attack surface: disable debug ports in production, harden telematics units and apps, secure backend APIs (many vehicle attacks have targeted cloud APIs rather than the car).

## Common mistakes

- **Flat in-vehicle networks** where infotainment can reach brakes.
- **Shared keys** across all vehicles.
- **Debug interfaces** left open in production.
- **Security only until start of production**, without vulnerability management for the vehicle's life.
- **Ignoring backend and app security.**

## Try it

Do a mini TARA for "unauthorised unlocking of the car via the phone app". Identify the asset, a damage scenario, two attack paths and two controls.

Possible answer: asset: the remote unlock function (integrity and authenticity of unlock commands) and the vehicle and its contents; damage scenario: theft of the vehicle or its contents, privacy loss (financial and operational impact, possibly safety if locks fail); attack paths: (1) stolen or phished user credentials used in the app, (2) a vulnerability in the backend API allowing unlock requests for other users' vehicles (broken object-level authorisation), or relay attacks on phone-as-key Bluetooth; controls: multi-factor authentication and device binding for the app, strict per-vehicle authorisation checks and rate limits in the backend, signed and fresh unlock commands verified by the vehicle, distance bounding for phone-as-key, and monitoring for unusual unlock patterns.

## Summary

- Connected vehicles have many attack surfaces; UN R155 requires a certified cybersecurity management system and ISO/SAE 21434 defines engineering activities including TARA.
- SecOC protects in-vehicle messages with MACs and freshness values against forgery and replay; keys belong in HSMs.
- Defence in depth combines segmentation, secure boot, secure diagnostics and updates, intrusion detection and lifelong vulnerability management.

## Key terms

- **TARA:** Threat analysis and risk assessment.
- **CSMS:** Cybersecurity management system required by UN R155.
- **SecOC:** AUTOSAR Secure Onboard Communication.
- **Freshness value:** A counter or timestamp preventing replay of messages.
- **HSM:** Hardware security module for keys and cryptographic operations.
