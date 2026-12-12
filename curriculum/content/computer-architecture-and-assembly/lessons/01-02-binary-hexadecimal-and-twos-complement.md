---
title: "Binary, hexadecimal and two's complement"
module: 1
position: 2
minutes: 30
objectives:
  - Convert numbers between decimal, binary and hexadecimal
  - Explain bits, bytes, words and byte order (endianness)
  - Represent negative integers with two's complement
  - Predict and detect integer overflow
skills: [data-representation]
sources:
  - title: "Bryant and O'Hallaron: CS:APP, Chapter 2 (Representing and manipulating information)"
    url: https://csapp.cs.cmu.edu/
  - title: "cppreference: Arithmetic types and integer overflow"
    url: https://en.cppreference.com/w/c/language/arithmetic_types
---

## Why this matters

Everything inside a computer is bits. Assembly, debuggers, network packets and file formats all show data in binary and hexadecimal. Many famous bugs (from video games wrapping scores to negative numbers, to rockets lost through integer conversions) come from not knowing how numbers are stored. This lesson gives you that model.

## Bases

- **Binary** (base 2): digits 0 and 1. `1011₂` = 8 + 0 + 2 + 1 = 11.
- **Hexadecimal** (base 16): digits 0–9 and A–F (10–15). Written `0x2F` = 2·16 + 15 = 47.
- One hex digit is exactly **4 bits**, so a byte (8 bits) is always two hex digits: `0x2F` = `0010 1111`.

| Decimal | Binary | Hex |
| --- | --- | --- |
| 0 | 0000 0000 | 0x00 |
| 10 | 0000 1010 | 0x0A |
| 127 | 0111 1111 | 0x7F |
| 128 | 1000 0000 | 0x80 |
| 255 | 1111 1111 | 0xFF |

To convert decimal to binary, repeatedly divide by 2 and read the remainders from bottom to top, or subtract the largest powers of two.

## Bits, bytes and words

- A **byte** is 8 bits (256 values). Memory is addressed in bytes.
- On x86-64, a **word** is 16 bits, a **doubleword** 32 bits and a **quadword** 64 bits (historical Intel names). C's `int` is usually 32 bits, `long` and pointers 64 bits on Linux.
- An **unsigned** n-bit number ranges from 0 to 2ⁿ − 1 (255 for 8 bits, 4,294,967,295 for 32 bits).

## Two's complement

Signed integers use **two's complement**: the top bit has a **negative** weight. For 8 bits, the weights are −128, 64, 32, 16, 8, 4, 2, 1:

- `0111 1111` = 127 (the maximum),
- `1000 0000` = −128 (the minimum),
- `1111 1111` = −1.

To negate a number: **invert all bits and add 1**. 5 = `0000 0101` → invert `1111 1010` → add 1 → `1111 1011` = −5. The great advantage: the same adder circuit works for signed and unsigned numbers; only the interpretation differs.

## Seeing it in C

```c
// file: bits.c
#include <stdio.h>
#include <stdint.h>
#include <string.h>

static void bits8(uint8_t v) { for (int i = 7; i >= 0; i--) putchar((v >> i) & 1 ? '1' : '0'); }

int main(void) {
    int8_t values[] = {5, -5, 127, -128, -1};
    for (int i = 0; i < 5; i++) {
        printf("%5d = ", values[i]);
        bits8((uint8_t)values[i]);
        printf(" = 0x%02X\n", (uint8_t)values[i]);
    }

    uint8_t u = 250;
    u = u + 10;                          /* unsigned wrap-around is well defined */
    printf("250 + 10 as uint8_t = %u\n", u);

    int8_t s = 127;
    s = (int8_t)(s + 1);                 /* conversion back to int8_t wraps on gcc */
    printf("127 + 1 as int8_t = %d\n", s);

    uint32_t x = 0x12345678;
    unsigned char b[4];
    memcpy(b, &x, 4);
    printf("bytes of 0x12345678 in memory: %02X %02X %02X %02X\n", b[0], b[1], b[2], b[3]);
    return 0;
}
```

```bash
gcc -Wall bits.c -o bits && ./bits
```

```text
    5 = 00000101 = 0x05
   -5 = 11111011 = 0xFB
  127 = 01111111 = 0x7F
 -128 = 10000000 = 0x80
   -1 = 11111111 = 0xFF
250 + 10 as uint8_t = 4
127 + 1 as int8_t = -128
bytes of 0x12345678 in memory: 78 56 34 12
```

## Overflow

- **Unsigned** arithmetic wraps around modulo 2ⁿ: 250 + 10 in 8 bits is 4. In C this is defined behaviour.
- **Signed** overflow in C (for `int` arithmetic) is **undefined behaviour**: the compiler may assume it never happens, with surprising results. The example converts back to `int8_t`, which wraps on gcc. To be safe, check before adding, or use compiler builtins such as `__builtin_add_overflow`.
- The CPU itself just adds bits and sets **flags** (carry for unsigned overflow, overflow for signed), lesson 3.2.

## Endianness

The last line shows **little-endian** byte order: x86-64 (and most Arm systems) store the **least significant byte first** at the lowest address. Network protocols traditionally use **big-endian** ("network byte order"), which is why functions like `htonl()` exist. You'll see little-endian byte order constantly in debuggers and memory dumps.

## Common mistakes

- **Mixing signed and unsigned** in comparisons: in C, `-1 < 1u` is false, because −1 is converted to a huge unsigned number.
- **Assuming signed overflow wraps** in C.
- **Reading memory dumps big-endian** on a little-endian machine.
- **Forgetting the range** of small types (`uint8_t` can't hold 256).

## Try it

1. Convert 200 to binary and hex. What value do those 8 bits have as `int8_t`?
2. What are the 8-bit two's complement bit patterns of −2 and −100?
3. How is the 32-bit value 0x0A0B0C0D stored in memory on x86-64, byte by byte from the lowest address?

Possible answers: 1. 200 = `1100 1000` = 0xC8; as `int8_t` it's 200 − 256 = −56. 2. −2 = `1111 1110` (0xFE); −100 = `1001 1100` (0x9C). 3. `0D 0C 0B 0A`.

## Summary

- Binary and hex describe bits; one hex digit is 4 bits, a byte two hex digits.
- Unsigned n-bit numbers range from 0 to 2ⁿ − 1; two's complement gives −2ⁿ⁻¹ to 2ⁿ⁻¹ − 1.
- Negate in two's complement by inverting and adding 1.
- Unsigned arithmetic wraps; signed overflow is undefined in C; x86-64 is little-endian.

## Key terms

- **Bit / byte:** A binary digit / 8 bits.
- **Hexadecimal:** Base 16, written with 0x.
- **Two's complement:** The standard representation of signed integers.
- **Overflow:** A result that doesn't fit in the available bits.
- **Endianness:** The order of bytes in memory (little-endian: least significant first).
