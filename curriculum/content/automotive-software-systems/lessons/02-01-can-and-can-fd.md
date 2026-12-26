---
title: CAN and CAN FD
module: 2
position: 1
minutes: 45
objectives:
  - Encode and decode CAN frames
  - Explain arbitration and error handling
  - Compare CAN, CAN FD and CAN XL
skills: [automotive-ee-communication]
sources:
  - title: "ISO 11898-1:2024: Controller area network, data link layer and physical coding sublayer"
    url: https://www.iso.org/standard/86384.html
  - title: "CAN in Automation (CiA): CAN FD, the basic idea"
    url: https://www.can-cia.org/can-knowledge/can-fd-the-basic-idea
  - title: "Linux kernel documentation: SocketCAN"
    url: https://docs.kernel.org/networking/can.html
---

## Why this matters

The **Controller Area Network (CAN)**, developed by Bosch in the 1980s, is still the most common in-vehicle network: engine, brakes, steering, airbags and body modules exchange signals over it in almost every car. It's cheap, robust against electrical noise and gives deterministic priority to important messages. Engineers who understand CAN frames, arbitration, signal encoding and bus load can read a vehicle's communication, design message catalogues and diagnose network problems.

## How CAN works

- A two-wire differential **bus** (CAN_H, CAN_L) shared by all nodes; no master.
- **Frames** carry an **identifier** (11-bit standard, 29-bit extended), up to 8 data bytes (classic CAN), a CRC and acknowledgement.
- The identifier is also the **priority**: during **arbitration**, nodes transmit their IDs bit by bit; a dominant 0 overrides a recessive 1, so the lowest ID wins without destroying the frame. Losers retry after the frame.
- **Bit stuffing**: after five identical bits, the transmitter inserts an opposite bit for synchronisation.
- **Error handling**: CRC, form, stuff, bit and ACK checks; error frames; error counters move faulty nodes to "error passive" and then **bus-off**, so one broken node can't block the bus forever.
- Signals (vehicle speed, brake pressure) are packed into frames according to a message catalogue, usually a **DBC** file: start bit, length, byte order, scale, offset.

## Frames, arbitration and signals in code

The example builds the bit stream of a classic CAN frame (with the CRC-15 polynomial and bit stuffing) to measure its length, simulates arbitration between three ECUs starting at once, decodes signals from a frame as a DBC file would describe them, and computes bus load:

```python
def crc15(bits):
    crc = 0
    for b in bits:
        nxt = b ^ ((crc >> 14) & 1); crc = (crc << 1) & 0x7FFF
        if nxt: crc ^= 0x4599
    return crc
def frame_bits(can_id, data):
    bits = [0] + [int(b) for b in f"{can_id:011b}"] + [0, 0, 0] + [int(b) for b in f"{len(data):04b}"]   # SOF, ID, RTR, IDE, r0, DLC
    bits += [int(b) for byte in data for b in f"{byte:08b}"]
    bits += [int(b) for b in f"{crc15(bits):015b}"]
    stuffed, run, last = [], 0, None
    for b in bits:
        stuffed.append(b); run = run + 1 if b == last else 1; last = b
        if run == 5: stuffed.append(1 - b); last = 1 - b; run = 1
    return stuffed + [1, 1, 1] + [1] * 7 + [1] * 3            # CRC delimiter, ACK slot+delimiter, EOF, interframe space
data = [0x10, 0x27, 0x00, 0x00, 0x82, 0x00, 0x00, 0x00]
bits = frame_bits(0x1A0, data)
print(f"frame 0x1A0 with 8 data bytes: {len(bits)} bits on the wire ({len(bits) - 111} stuff bits)")
contenders = {"ABS 0x0A8": 0x0A8, "engine 0x1A0": 0x1A0, "door 0x3B1": 0x3B1}
alive = dict(contenders)
for i in range(10, -1, -1):                                    # IDs sent most significant bit first
    bus = min((v >> i) & 1 for v in alive.values())            # dominant 0 wins on the wire
    alive = {k: v for k, v in alive.items() if (v >> i) & 1 == bus}
print("arbitration winner:", list(alive)[0], "(lowest ID = highest priority)")
def signal(data, start, length, scale, offset):                # little-endian (Intel) signal
    raw = int.from_bytes(bytes(data), "little") >> start & ((1 << length) - 1)
    return raw * scale + offset
print(f"decoded: vehicle speed {signal(data, 0, 16, 0.01, 0):.2f} km/h, coolant temperature {signal(data, 32, 8, 1, -40)} degC")
messages = [(0x0A8, 8, 10), (0x1A0, 8, 10), (0x1B0, 8, 20), (0x2C0, 6, 50), (0x3B1, 4, 100), (0x0F0, 8, 5)]   # id, bytes, period ms
messages += [(0x100 + i, 8, 10) for i in range(14)]               # plus 14 other 10 ms messages
for bitrate in (500_000, 250_000):
    load = sum(len(frame_bits(i, [0x55] * n)) * (1000 / p) for i, n, p in messages) / bitrate
    print(f"bus load at {bitrate // 1000} kbit/s: {load:.1%}")
```

```text
frame 0x1A0 with 8 data bytes: 123 bits on the wire (12 stuff bits)
arbitration winner: ABS 0x0A8 (lowest ID = highest priority)
decoded: vehicle speed 100.00 km/h, coolant temperature 90 degC
bus load at 500 kbit/s: 42.1%
bus load at 250 kbit/s: 84.2%
```

An 8-byte classic CAN frame takes over a hundred bits on the wire for 64 bits of data, plus stuff bits that depend on the content, so CAN's efficiency is around 50%. Arbitration lets the ABS message with the lowest ID win, which is why safety-critical messages get low identifiers. The decoded values come from scaling and offsetting raw bits exactly as a DBC file specifies. Bus load matters: designers usually keep CAN below roughly 50–70% to leave room for bursts and retransmissions, so halving the bit rate here would push the network uncomfortably high.

## CAN FD and CAN XL

- **CAN FD** (flexible data-rate): up to **64 data bytes**, and a faster bit rate in the data phase (commonly 2–5 Mbit/s, while arbitration stays at the classic rate), plus a stronger CRC. Widely used in newer vehicles for more data per frame.
- **CAN XL**: up to 2,048 data bytes and higher data-phase rates, bridging the gap toward Ethernet for zone architectures.
- **Security**: CAN has no built-in authentication; secured messages use **SecOC** (AUTOSAR Secure Onboard Communication) with message authentication codes and freshness values (lesson 4.3).

## Common mistakes

- **High bus load** leaving no margin.
- **Wrong byte order or scaling** when decoding signals (Intel vs Motorola).
- **Priority inversion** by giving critical messages high IDs.
- **Missing termination** (120 Ω at each end) causing reflections.
- **Assuming CAN is secure.**

## Try it

A new driver-assistance ECU needs to send a 40-byte object list every 20 ms on a classic CAN network at 500 kbit/s that's already at 45% load. What are your options?

Possible answer: on classic CAN the 40 bytes need five frames every 20 ms (about 250 frames per second, roughly 6% extra load at 500 kbit/s, taking the bus to around 51%: workable but with shrinking margin); better options are to move this ECU and its consumers to a CAN FD network (one 48-byte frame at a fast data rate), compress or reduce the object list, or use automotive Ethernet if more sensors will follow. Whatever you choose, recompute worst-case latencies of existing messages.

## Summary

- CAN is a robust, multi-master bus where identifiers define priority through non-destructive arbitration.
- Frames carry up to 8 bytes (64 with CAN FD); signals are packed and scaled as described in DBC files.
- Keep bus load within margins, assign IDs by priority, and add SecOC where authentication is needed.

## Key terms

- **Arbitration:** The bitwise process deciding which node transmits when several start at once.
- **Bit stuffing:** Inserting complementary bits after five identical bits.
- **DBC file:** A database describing CAN messages and signals.
- **Bus-off:** The state of a node disconnected after too many errors.
- **CAN FD:** CAN with flexible data rate and up to 64 data bytes.
