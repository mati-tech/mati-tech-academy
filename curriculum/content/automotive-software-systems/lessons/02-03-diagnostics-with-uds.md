---
title: Diagnostics with UDS
module: 2
position: 3
minutes: 45
objectives:
  - Use UDS services and responses
  - Read and clear trouble codes
  - Explain secure diagnostic access
skills: [automotive-ee-communication, automotive-safety-security]
sources:
  - title: "ISO 14229-1:2020: Unified diagnostic services (UDS), application layer"
    url: https://www.iso.org/standard/72439.html
  - title: "ISO 15765-2:2024: Diagnostic communication over CAN (ISO-TP)"
    url: https://www.iso.org/standard/84211.html
  - title: "Linux kernel documentation: ISO 15765-2 (ISO-TP) socket protocol"
    url: https://docs.kernel.org/networking/iso15765-2.html
---

## Why this matters

Every ECU must be diagnosable: workshops read fault codes, engineers read internal values during development, production lines flash software and configure variants, and OTA updates reprogram ECUs in the field. **Unified Diagnostic Services (UDS, ISO 14229)** is the standard protocol for all of this, carried over CAN with ISO-TP segmentation or over Ethernet with DoIP (ISO 13400). Diagnostics are also a major attack surface, since they can rewrite software, so they must be protected.

## How UDS works

A **tester** (workshop tool, flashing station, central computer) sends a **request** with a **service ID (SID)**; the ECU replies with a **positive response** (SID + 0x40) or a **negative response** (0x7F, SID, **negative response code**, NRC).

| SID | Service | Use |
|---|---|---|
| 0x10 | DiagnosticSessionControl | Switch default / programming / extended session |
| 0x11 | ECUReset | Restart the ECU |
| 0x22 / 0x2E | Read / WriteDataByIdentifier | Read VIN (DID 0xF190), versions, live values; write configuration |
| 0x27 | SecurityAccess | Seed-key unlock for protected services |
| 0x19 / 0x14 | ReadDTCInformation / ClearDiagnosticInformation | Diagnostic trouble codes |
| 0x31 | RoutineControl | Run routines (erase memory, self-tests) |
| 0x34 / 0x36 / 0x37 | RequestDownload / TransferData / RequestTransferExit | Flash software |
| 0x3E | TesterPresent | Keep a non-default session alive |

Common NRCs: 0x11 service not supported, 0x13 incorrect length, 0x22 conditions not correct, 0x31 request out of range, 0x33 security access denied, 0x35 invalid key, 0x7F service not supported in active session, 0x78 response pending.

## A UDS conversation

The example implements a small simulated ECU and a tester session: reading the VIN, trying a protected write, unlocking with seed and key (a deliberately simple toy algorithm; real ECUs use cryptographic schemes), writing, and reading and clearing trouble codes. It also shows how ISO-TP splits a long response into CAN frames:

```python
import secrets
class ECU:
    def __init__(self):
        self.session, self.unlocked, self.seed = 0x01, False, None
        self.dids = {0xF190: b"WVWZZZ1KZAW000123", 0xF195: b"SW 2.4.1", 0x0101: bytes([0x3C])}   # VIN, software version, a setting
        self.dtcs = [(0xC07300, 0x09), (0x011600, 0x2F)]          # (DTC, status byte)
    def handle(self, req):
        sid = req[0]
        if sid == 0x10:
            self.session = req[1]; self.unlocked = False; return bytes([0x50, req[1], 0x00, 0x32, 0x01, 0xF4])
        if sid == 0x22:
            did = int.from_bytes(req[1:3], "big")
            return bytes([0x62]) + req[1:3] + self.dids[did] if did in self.dids else bytes([0x7F, sid, 0x31])
        if sid == 0x27 and req[1] == 0x01:
            if self.session != 0x03: return bytes([0x7F, sid, 0x7F])
            self.seed = secrets.token_bytes(4); return bytes([0x67, 0x01]) + self.seed
        if sid == 0x27 and req[1] == 0x02:
            ok = self.seed and req[2:] == toy_key(self.seed); self.unlocked = bool(ok)
            return bytes([0x67, 0x02]) if ok else bytes([0x7F, sid, 0x35])
        if sid == 0x2E:
            if not self.unlocked: return bytes([0x7F, sid, 0x33])
            self.dids[int.from_bytes(req[1:3], "big")] = req[3:]; return bytes([0x6E]) + req[1:3]
        if sid == 0x19 and req[1] == 0x02:
            return bytes([0x59, 0x02, 0xFF]) + b"".join(d.to_bytes(3, "big") + bytes([s]) for d, s in self.dtcs if s & req[2])
        if sid == 0x14: self.dtcs.clear(); return bytes([0x54])
        return bytes([0x7F, sid, 0x11])
def toy_key(seed): return bytes((b ^ 0x5A) + 1 & 0xFF for b in seed)   # NOT a real algorithm: real keys use cryptography
NRC = {0x11: "serviceNotSupported", 0x31: "requestOutOfRange", 0x33: "securityAccessDenied", 0x35: "invalidKey", 0x7F: "serviceNotSupportedInActiveSession"}
ecu = ECU()
def ask(label, req):
    res = ecu.handle(bytes(req))
    text = f"negative: {NRC[res[2]]}" if res[0] == 0x7F else f"positive {res.hex(' ')}"
    print(f"{label:38} -> {text}")
    return res
vin = ask("read VIN (22 F1 90)", [0x22, 0xF1, 0x90]); print(f"{'':38}    VIN = {vin[3:].decode()}")
ask("write setting without unlocking", [0x2E, 0x01, 0x01, 0x40])
ask("request seed in default session", [0x27, 0x01])
ask("enter extended session (10 03)", [0x10, 0x03])
seed = ask("request seed (27 01)", [0x27, 0x01])[2:]
ask("send wrong key", [0x27, 0x02, 0, 0, 0, 0])
seed = ask("request a new seed", [0x27, 0x01])[2:]
ask("send correct key (27 02)", [0x27, 0x02, *toy_key(seed)])
ask("write setting (2E 01 01 40)", [0x2E, 0x01, 0x01, 0x40])
dtc = ask("read confirmed DTCs (19 02 08)", [0x19, 0x02, 0x08])
print(f"{'':38}    DTCs: {[dtc[i:i + 3].hex().upper() for i in range(3, len(dtc), 4)]}")
ask("clear DTCs (14 FF FF FF)", [0x14, 0xFF, 0xFF, 0xFF])
def isotp(payload):                                         # split a long response into CAN frames (8 bytes each)
    if len(payload) <= 7: return [bytes([len(payload)]) + payload]
    frames = [bytes([0x10 | len(payload) >> 8, len(payload) & 0xFF]) + payload[:6]]
    rest, sn = payload[6:], 1
    while rest: frames.append(bytes([0x20 | sn & 0xF]) + rest[:7]); rest, sn = rest[7:], sn + 1
    return frames
print("ISO-TP frames for the VIN response:", [f.hex(" ") for f in isotp(vin)])
```

```text
read VIN (22 F1 90)                    -> positive 62 f1 90 57 56 57 5a 5a 5a 31 4b 5a 41 57 30 30 30 31 32 33
                                          VIN = WVWZZZ1KZAW000123
write setting without unlocking        -> negative: securityAccessDenied
request seed in default session        -> negative: serviceNotSupportedInActiveSession
enter extended session (10 03)         -> positive 50 03 00 32 01 f4
request seed (27 01)                   -> positive 67 01 81 d4 58 9b
send wrong key                         -> negative: invalidKey
request a new seed                     -> positive 67 01 07 27 71 fa
send correct key (27 02)               -> positive 67 02
write setting (2E 01 01 40)            -> positive 6e 01 01
read confirmed DTCs (19 02 08)         -> positive 59 02 ff c0 73 00 09 01 16 00 2f
                                          DTCs: ['C07300', '011600']
clear DTCs (14 FF FF FF)               -> positive 54
ISO-TP frames for the VIN response: ['10 14 62 f1 90 57 56 57', '21 5a 5a 5a 31 4b 5a 41', '22 57 30 30 30 31 32 33']
```

Reading the VIN works in the default session; writing is refused until the tester has switched to the extended session and passed the seed-key challenge, and a wrong key is rejected. The trouble-code request returns only codes with the "confirmed" status bit (0x08) set. The 20-byte VIN response doesn't fit in one CAN frame, so ISO-TP sends a first frame announcing the length and consecutive frames with sequence numbers (after the receiver's flow-control frame, not shown).

## Securing diagnostics

The classic seed-key scheme with secret algorithms has been broken repeatedly. Modern ECUs use **authentication service 0x29** (ISO 14229-1:2020) with certificates, gate diagnostic access through the central gateway, limit attempts with delays, and log access. Flashing requires signed software (lesson 5.3).

## Common mistakes

- **Weak or shared seed-key algorithms.**
- **Diagnostic services available in the default session** that should be protected.
- **Forgetting response-pending (0x78)** handling for slow operations.
- **No session timeout** (S3 timer) handling.
- **Clearing DTCs without recording freeze-frame data** for analysis.

## Try it

A workshop tool reports "negative response 0x7F 0x31 0x22" when trying to start an actuator test routine. Interpret it and suggest what to check.

Possible answer: 0x7F means negative response, 0x31 is the RoutineControl service, and NRC 0x22 is "conditions not correct": the ECU refuses because a precondition isn't met, for example the engine is running, the vehicle is moving, the voltage is too low or the wrong session is active. Check the routine's documented preconditions (ignition on, engine off, speed zero, extended session, battery voltage), fix them and retry.

## Summary

- UDS requests use service IDs; responses are positive (SID + 0x40) or negative (0x7F with an NRC).
- Sessions, security access and conditions control which services are allowed; ISO-TP segments long messages over CAN.
- Diagnostics are an attack surface: use certificate-based authentication, gateway filtering and signed software.

## Key terms

- **UDS:** Unified Diagnostic Services (ISO 14229).
- **DID:** Data identifier, a 16-bit ID for a readable or writable value.
- **DTC:** Diagnostic trouble code.
- **NRC:** Negative response code.
- **ISO-TP:** The transport protocol segmenting diagnostic messages over CAN.
