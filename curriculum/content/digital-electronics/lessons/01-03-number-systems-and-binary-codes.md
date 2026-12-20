---
title: Number systems and binary codes
module: 1
position: 3
minutes: 30
objectives:
  - Convert between binary, decimal and hexadecimal
  - Represent negative numbers with two's complement
  - Use BCD, Gray code and ASCII
skills: [digital-logic-design]
sources:
  - title: "All About Circuits: Numeration systems"
    url: https://www.allaboutcircuits.com/textbook/digital/chpt-1/numeration-systems/
  - title: "Wikipedia: Two's complement"
    url: https://en.wikipedia.org/wiki/Two%27s_complement
  - title: "Wikipedia: Gray code"
    url: https://en.wikipedia.org/wiki/Gray_code
---

## Why this matters

Hardware only has bits, so every number, letter and instruction is a **code**: an agreed pattern of 0s and 1s. Register maps in datasheets, memory addresses, colours (`#FF8800`) and network masks are written in binary or hexadecimal. You'll read them every day in embedded and hardware work.

## Positional number systems

In base b, each position is worth b to a power. `1011` in binary is 1×8 + 0×4 + 1×2 + 1×1 = 11.

**Hexadecimal** (base 16, digits 0–9 and A–F) is shorthand for binary: each hex digit is exactly four bits. `0x3C` = `0011 1100` = 60.

```python
for n in [11, 60, 255, 1000]:
    print(f"{n:5} = 0b{n:012b} = 0x{n:03X}")

print(int("1011", 2), int("3C", 16), int("0o17", 8))     # parse from other bases

def to_base(n, base):                                     # repeated division
    digits = "0123456789ABCDEF"
    out = ""
    while n:
        n, r = divmod(n, base)
        out = digits[r] + out
    return out or "0"
print(to_base(1000, 2), to_base(1000, 16))
```

```text
   11 = 0b000000001011 = 0x00B
   60 = 0b000000111100 = 0x03C
  255 = 0b000011111111 = 0x0FF
 1000 = 0b001111101000 = 0x3E8
11 60 15
1111101000 3E8
```

With n bits you can represent 2ⁿ values: 0 to 2ⁿ − 1 unsigned. 8 bits (a byte) gives 0–255.

## Negative numbers: two's complement

Almost all hardware uses **two's complement**: the top bit has a negative weight. In 8 bits, `1111 1111` is −128 + 127 = −1. To negate: invert all bits and add 1. The range for n bits is −2ⁿ⁻¹ to 2ⁿ⁻¹ − 1 (−128 to 127 for 8 bits).

```python
def twos(value, bits=8):
    return format(value & (2**bits - 1), f"0{bits}b")     # wrap into n bits

def from_twos(pattern):
    bits = len(pattern)
    v = int(pattern, 2)
    return v - 2**bits if pattern[0] == "1" else v

for v in [5, -5, -1, 127, -128]:
    print(f"{v:5} -> {twos(v)}")
print(from_twos("11111011"), from_twos("01111111"))
a, b = 100, 50                                            # 100 + 50 overflows 8-bit signed
s = from_twos(twos(a + b))
print(f"{a} + {b} in 8 bits = {s} (overflow)")
```

```text
    5 -> 00000101
   -5 -> 11111011
   -1 -> 11111111
  127 -> 01111111
 -128 -> 10000000
-5 127
100 + 50 in 8 bits = -106 (overflow)
```

The same adder circuit works for signed and unsigned numbers; only the interpretation changes. That's why two's complement won.

## Other codes

- **BCD** (binary-coded decimal): each decimal digit in 4 bits. 59 = `0101 1001`. Used by real-time clock chips and displays.
- **Gray code**: successive values differ in **one** bit (00, 01, 11, 10), so a rotary encoder never shows a false intermediate value while switching.
- **ASCII**: 7-bit codes for characters; `'A'` is 65 (0x41). **UTF-8** extends it for all languages using 1–4 bytes.
- **Parity bit**: an extra bit making the count of 1s even (or odd) to detect single-bit errors.

## Common mistakes

- **Confusing signed and unsigned** interpretations of the same bits.
- **Forgetting overflow**: 8-bit signed 100 + 50 is −106.
- **Miscounting hex digits**: each is four bits, so 0xFF is 8 bits.
- **Treating BCD as binary**: BCD `0001 0010` is 12, binary is 18.

## Try it

Convert 200 to binary and hex, write −20 in 8-bit two's complement, and give the Gray code for 2 and 3 (2 bits).

Possible answer: 200 = `1100 1000` = 0xC8; −20 = `1110 1100` (20 is `0001 0100`, invert to `1110 1011`, add 1); Gray 2 = `11`, 3 = `10`.

## Summary

- Binary is base 2; hex groups four bits per digit; n bits give 2ⁿ values.
- Two's complement represents negatives so one adder handles signed and unsigned numbers.
- BCD, Gray code, ASCII and parity are codes for specific jobs.

## Key terms

- **Bit / byte:** A binary digit / eight bits.
- **Hexadecimal:** Base-16 notation, four bits per digit.
- **Two's complement:** Signed representation where the top bit has negative weight.
- **Overflow:** A result too large for the available bits.
- **Gray code:** A code where consecutive values differ by one bit.
- **BCD:** Each decimal digit stored in four bits.
