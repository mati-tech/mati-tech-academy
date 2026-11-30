---
title: Bits, bytes and units
module: 2
position: 1
minutes: 20
objectives:
  - Explain what a bit and a byte are
  - Convert between bytes, KB, MB, GB and TB
  - Explain the difference between KB and KiB, and between megabits and megabytes
skills: [data-representation]
sources:
  - title: "NIST: Prefixes for binary multiples"
    url: https://physics.nist.gov/cuu/Units/binary.html
  - title: "Wikipedia: Binary prefix"
    url: https://en.wikipedia.org/wiki/Binary_prefix
  - title: "CS50x 2026, Lecture 0 notes"
    url: https://cs50.harvard.edu/x/notes/0/
---

## Why this matters

"64 GB phone", "1 TB drive", "100 Mbps internet". These numbers decide what you can store and how long a download takes. They also hide two traps that confuse almost everyone. After this lesson you'll be able to read them correctly.

## Bits and bytes

Inside a computer, everything is stored with tiny switches that are either **off** or **on**. We write these two states as **0** and **1**. One 0-or-1 value is a **bit** (short for *binary digit*).

One bit can only say yes or no, so computers group bits together. A group of **8 bits** is a **byte**. With 8 bits there are 2 × 2 × 2 × 2 × 2 × 2 × 2 × 2 = **256** different patterns, so one byte can store a number from 0 to 255, or one letter of English text.

## Bigger units

Files are much bigger than one byte, so we use prefixes, the same ones as in kilometre and kilogram:

| Unit | Symbol | Size |
| --- | --- | --- |
| kilobyte | KB | 1,000 bytes |
| megabyte | MB | 1,000 KB = 1,000,000 bytes |
| gigabyte | GB | 1,000 MB = 1,000,000,000 bytes |
| terabyte | TB | 1,000 GB = 1,000,000,000,000 bytes |

Each step up is **× 1,000**; each step down is **÷ 1,000**.

### Trap 1: 1,000 or 1,024?

Because computers count in twos, people used to say "kilobyte" for 1,024 bytes (2¹⁰), which is close to 1,000. That clashes with the normal meaning of "kilo" (a kilometre is exactly 1,000 metres). To fix this, standards bodies created separate **binary prefixes**:

| Binary unit | Symbol | Size |
| --- | --- | --- |
| kibibyte | KiB | 1,024 bytes |
| mebibyte | MiB | 1,024 KiB = 1,048,576 bytes |
| gibibyte | GiB | 1,024 MiB = 1,073,741,824 bytes |

This explains a common surprise. A drive sold as **1 TB** holds 1,000,000,000,000 bytes. Windows counts in units of 1,024 but labels them "GB", so it shows the drive as about **931 GB**. No space is missing; it's the same number of bytes measured with a different unit.

### Trap 2: bits or bytes?

Internet speeds are measured in **bits per second**, with a small **b**: **Mbps** means megabits per second. File sizes use bytes, with a capital **B**: **MB**.

Since 1 byte = 8 bits, divide a speed in Mbps by 8 to get megabytes per second:

> 100 Mbps ÷ 8 = **12.5 MB per second**

## Example: how long will this download take?

You want to download a 2 GB game on a 100 Mbps connection.

1. 2 GB = 2,000 MB.
2. 100 Mbps ÷ 8 = 12.5 MB per second.
3. 2,000 MB ÷ 12.5 MB/s = **160 seconds**, a bit under 3 minutes (real downloads are usually a little slower).

## Try it

1. How many megabytes is 3.5 GB?
2. How many bytes are in 4 KiB?
3. Your connection is 40 Mbps. How many MB per second is that?

Answers: 3,500 MB; 4,096 bytes; 5 MB/s.

## Summary

- A bit is a single 0 or 1. A byte is 8 bits and has 256 possible values.
- KB, MB, GB and TB go up in steps of 1,000.
- KiB, MiB and GiB go up in steps of 1,024; Windows shows these but labels them "GB".
- Internet speed is in bits per second (Mb); file size is in bytes (MB). Divide by 8 to convert.

## Key terms

- **Bit:** A single binary digit, 0 or 1.
- **Byte:** A group of 8 bits.
- **Gigabyte (GB):** 1,000,000,000 bytes.
- **Gibibyte (GiB):** 1,073,741,824 bytes (2³⁰).
- **Mbps:** Megabits per second, a unit of network speed.
