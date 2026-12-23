---
title: File formats and protocols
module: 5
position: 1
minutes: 35
objectives:
  - Reverse a binary file format
  - Analyse an unknown network protocol
  - Document formats for reimplementation
skills: [binary-static-analysis]
sources:
  - title: "Kaitai Struct: declarative binary format descriptions"
    url: https://kaitai.io/
  - title: "Wireshark documentation"
    url: https://www.wireshark.org/docs/
  - title: "ImHex hex editor (patterns language)"
    url: https://github.com/WerWolv/ImHex
---

## Why this matters

Much reverse engineering isn't about code but about **data**: an undocumented file format from discontinued software, a save file, a device's configuration blob, or the protocol between an app and its hardware. Understanding the format lets you migrate data, build compatible tools and find parsing bugs (parsers of untrusted data are a classic source of vulnerabilities).

## Approach for file formats

1. **Collect samples**, ideally ones that differ in one known way (same document with one extra line, a counter incremented by one).
2. Look at the **hex dump**: magic bytes at the start, readable strings, repeating patterns, zero padding.
3. Look for **lengths and offsets**: small integers that match the sizes of following data.
4. Determine **endianness** and integer sizes (little-endian is common on PCs).
5. **Diff** samples to map changes to fields.
6. Check for **compression** (zlib starts with `78 9c`, gzip with `1f 8b`) or encryption (high entropy).
7. Find the **parser in the program** (Ghidra: references to `fread` or to the magic bytes) to confirm field meanings.
8. **Document** the format (a table, Kaitai Struct or ImHex pattern) and test it with a parser.

## Worked example: a mystery save file

A game's save file `slot1.sav` (we generate it here so the example is self-contained, and look at it as if we had no documentation):

```python
# file: make_sample.py
import struct, zlib
name = "Mati".encode()
items = [(101, 3), (205, 1), (999, 12)]
body = struct.pack("<B", len(name)) + name + struct.pack("<IH", 1250, len(items))
body += b"".join(struct.pack("<HH", i, q) for i, q in items)
header = b"MSAV" + struct.pack("<HI", 2, len(body))
open("slot1.sav", "wb").write(header + body + struct.pack("<I", zlib.crc32(body)))
```

```text
000000 4d 53 41 56 02 00 17 00 00 00 04 4d 61 74 69 e2  >MSAV.......Mati.<
000010 04 00 00 03 00 65 00 03 00 cd 00 01 00 e7 03 0c  >.....e..........<
000020 00 2d c5 14 55                                   >.-..U<
000025
```

Reading it:

| Offset | Bytes | Interpretation |
|---|---|---|
| 0x00 | `4d 53 41 56` | Magic "MSAV" |
| 0x04 | `02 00` | 16-bit little-endian 2: probably a format version |
| 0x06 | `17 00 00 00` | 32-bit 23: exactly the number of bytes from 0x0a to just before the last 4: a body length |
| 0x0a | `04` then `4d 61 74 69` | Length-prefixed string "Mati" (player name) |
| 0x0f | `e2 04 00 00` | 32-bit 1250: maybe coins or score (confirm by changing it in the game) |
| 0x13 | `03 00` | Count 3, followed by 3 × 4-byte records |
| 0x15 | `65 00 03 00` … | Pairs of 16-bit values: (101, 3), (205, 1), (999, 12): item ID and quantity |
| 0x21 | `2d c5 14 55` | Checksum: test whether it's CRC-32 of the body (it's a common choice) |

Then write a parser and check every hypothesis, including the checksum:

```python
# file: parse.py
import struct, zlib
data = open("slot1.sav", "rb").read()
assert data[:4] == b"MSAV", "bad magic"
version, body_len = struct.unpack_from("<HI", data, 4)
body = data[10:10 + body_len]
(crc,) = struct.unpack_from("<I", data, 10 + body_len)
print(f"version {version}, body {body_len} bytes, crc ok: {crc == zlib.crc32(body)}")
n = body[0]; name = body[1:1 + n].decode()
coins, count = struct.unpack_from("<IH", body, 1 + n)
items = [struct.unpack_from("<HH", body, 1 + n + 6 + 4 * k) for k in range(count)]
print(f"player {name!r}, coins {coins}, items {items}")
```

```text
version 2, body 23 bytes, crc ok: True
player 'Mati', coins 1250, items [(101, 3), (205, 1), (999, 12)]
```

The checksum hypothesis holds, which also tells us that editing the file requires recomputing the CRC.

## Network protocols

- **Capture** traffic with Wireshark or tcpdump in a controlled setup (your own device, test accounts).
- Identify transport (TCP, UDP, WebSocket), then message boundaries (length prefixes, delimiters, fixed sizes), message types (a type byte or field), sequence numbers and checksums.
- For **TLS**, you see only metadata unless you control an endpoint: use the app's debug options, `SSLKEYLOGFILE` for browsers and some libraries, an intercepting proxy with a trusted test certificate (mitmproxy, Burp), or hook the TLS library before encryption (Frida on `SSL_write`).
- **Replay and mutate** messages against your own test server or device to confirm fields, and only against systems you're authorised to test.
- Tools: Wireshark dissectors written in Lua, Scapy for crafting packets, Netzob and similar for automated inference.

## Documenting

A good format specification lists every field with offset, size, type, endianness, meaning, valid values and examples, plus checksums and versions. Declarative descriptions such as **Kaitai Struct** generate parsers in many languages and visualisers, so your documentation is also testable code.

## Common mistakes

- **Only one sample**, so you can't tell constants from variables.
- **Ignoring endianness and signedness.**
- **Guessing checksums** without verifying.
- **Undocumented findings** that can't be reused.
- **Intercepting traffic of systems or users you aren't authorised to test.**

## Try it

You have two configuration files exported from a router: one with Wi-Fi enabled, one with it disabled. They're the same size, but 20 bytes differ, and the differing bytes look random. What does that suggest, and what next?

Possible answer: a one-bit change causing 20 random-looking bytes to differ suggests the content is encrypted or compressed and/or protected by a hash (for example 16 changed bytes of one cipher block plus a 4-byte checksum, or a 20-byte SHA-1 hash). Next: check entropy across the file, look for headers (compression magic, IVs), and find the export code in the router firmware (lesson 6.1) to identify the algorithm and key handling.

## Summary

- Reverse formats from several controlled samples: magic numbers, lengths, offsets, endianness, compression and checksums.
- Confirm hypotheses with a parser (and with the original program's parsing code), then document formally.
- For protocols, capture and dissect traffic in authorised setups, handling TLS by controlling an endpoint.

## Key terms

- **Magic bytes:** A fixed signature identifying a file format.
- **Endianness:** Byte order of multi-byte values.
- **Length prefix:** A field giving the size of following data.
- **Checksum:** A value for detecting corruption (CRC-32, Adler-32).
- **Kaitai Struct:** A language for describing binary formats.
- **Dissector:** A Wireshark module decoding a protocol.
