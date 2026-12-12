---
title: Logic gates and arithmetic
module: 1
position: 3
minutes: 30
objectives:
  - Describe the AND, OR, NOT, XOR and NAND gates with truth tables
  - Build a half adder and a full adder from gates
  - Chain full adders into a ripple-carry adder
  - Explain how the CPU detects carry and overflow
skills: [cpu-architecture, data-representation]
sources:
  - title: "Nand2Tetris: The Elements of Computing Systems"
    url: https://www.nand2tetris.org/
  - title: "Bryant and O'Hallaron: CS:APP, Chapter 4 (Logic design)"
    url: https://csapp.cs.cmu.edu/
---

## Why this matters

How can a lump of silicon add numbers? With **logic gates**: tiny circuits made of transistors that combine 0s and 1s. A handful of gate types, repeated billions of times, build every adder, multiplexer, register and processor. Seeing how an adder is built makes carry, overflow and the speed of arithmetic concrete.

## The basic gates

| A | B | AND | OR | XOR | NAND |
| --- | --- | --- | --- | --- | --- |
| 0 | 0 | 0 | 0 | 0 | 1 |
| 0 | 1 | 0 | 1 | 1 | 1 |
| 1 | 0 | 0 | 1 | 1 | 1 |
| 1 | 1 | 1 | 1 | 0 | 0 |

**NOT** inverts one input. **NAND** (NOT AND) is **universal**: any circuit can be built from NAND gates alone, which is exactly what the Nand2Tetris course does, from NAND to a working computer.

These are the same operations as C's bitwise operators `&`, `|`, `^` and `~`, applied to one bit.

## Adding two bits: the half adder

Adding two bits gives a sum bit and a carry bit:

- sum = A XOR B
- carry = A AND B

(1 + 1 = 10₂: sum 0, carry 1.)

## The full adder

To add multi-bit numbers, each position must also add the **carry in** from the position to its right:

- sum = A XOR B XOR Cin
- Cout = (A AND B) OR (Cin AND (A XOR B))

## A ripple-carry adder

Chain full adders: the carry out of bit 0 feeds bit 1, and so on. Here's an 8-bit adder built only from bitwise gate operations, checked against normal addition, also showing the **carry** and **overflow** signals the CPU produces:

```c
// file: adder.c
#include <stdio.h>
#include <stdint.h>

static unsigned full_adder(unsigned a, unsigned b, unsigned cin, unsigned *cout) {
    unsigned s = a ^ b ^ cin;
    *cout = (a & b) | (cin & (a ^ b));
    return s;
}

/* add two 8-bit numbers one bit at a time, like hardware */
static uint8_t ripple_add(uint8_t x, uint8_t y, unsigned *carry, unsigned *overflow) {
    uint8_t result = 0;
    unsigned c = 0, c_into_top = 0;
    for (int i = 0; i < 8; i++) {
        if (i == 7) c_into_top = c;
        unsigned s = full_adder((x >> i) & 1u, (y >> i) & 1u, c, &c);
        result |= (uint8_t)(s << i);
    }
    *carry = c;                         /* carry out of the top bit: unsigned overflow */
    *overflow = c ^ c_into_top;         /* signed overflow: carries into and out of top differ */
    return result;
}

int main(void) {
    uint8_t pairs[][2] = {{25, 17}, {200, 100}, {100, 50}, {0xFF, 0x01}};
    for (int i = 0; i < 4; i++) {
        uint8_t a = pairs[i][0], b = pairs[i][1];
        unsigned cf, of;
        uint8_t r = ripple_add(a, b, &cf, &of);
        printf("%3u + %3u = %3u (check %3u) | as signed %4d + %4d = %4d | carry=%u overflow=%u\n",
               a, b, r, (uint8_t)(a + b), (int8_t)a, (int8_t)b, (int8_t)r, cf, of);
    }
    return 0;
}
```

```text
 25 +  17 =  42 (check  42) | as signed   25 +   17 =   42 | carry=0 overflow=0
200 + 100 =  44 (check  44) | as signed  -56 +  100 =   44 | carry=1 overflow=0
100 +  50 = 150 (check 150) | as signed  100 +   50 = -106 | carry=0 overflow=1
255 +   1 =   0 (check   0) | as signed   -1 +    1 =    0 | carry=1 overflow=0
```

Read the lines:

- 25 + 17: fine for both interpretations.
- 200 + 100: the unsigned answer 300 doesn't fit, so the **carry** flag is set (300 − 256 = 44). As signed numbers it's −56 + 100 = 44, which is correct, so no signed overflow.
- 100 + 50: as unsigned, 150 is fine; as signed, two positives gave a negative (−106): **overflow** is set.
- 255 + 1: unsigned wraps to 0 with a carry; as signed, −1 + 1 = 0 is correct.

The same bits, the same adder: the CPU computes both flags and the program decides which one matters (lesson 3.2).

## Speed

In a ripple-carry adder, each bit waits for the carry from the previous one, so a 64-bit addition would wait through 64 stages. Real CPUs use **carry-lookahead** and similar designs that compute carries in parallel, so a 64-bit add takes about one clock cycle. Multiplication and division use much larger circuits, which is why division is slow (tens of cycles) compared with addition.

## Beyond adders

Gates also build:

- **multiplexers** that choose between inputs (the ALU picks add, AND, OR… with a multiplexer);
- **flip-flops and latches** that store one bit, the basis of registers;
- **decoders** that select one memory row or register out of many.

## Common mistakes

- **Confusing XOR with OR**: 1 XOR 1 is 0.
- **Thinking carry means signed overflow**: they're different signals.
- **Forgetting the carry in** when chaining adders.

## Try it

1. Build the truth table of the full adder (8 rows) and check two rows against the formulas.
2. Add 0111 0000 and 0101 0000 by hand as 8-bit numbers. Are carry and signed overflow set?

Possible answers: 1. Rows with sum and carry: 000→0,0; 001→1,0; 010→1,0; 011→0,1; 100→1,0; 101→0,1; 110→0,1; 111→1,1. 2. 112 + 80 = 192 = 1100 0000. No carry out of bit 7 (192 < 256), but two positive signed numbers gave a negative result (−64), so signed overflow is set.

## Summary

- AND, OR, NOT, XOR and NAND are the building blocks; NAND alone is universal.
- Half adders add two bits; full adders add a carry too; chaining them adds whole numbers.
- Carry signals unsigned overflow; signed overflow happens when the carries into and out of the top bit differ.
- Real CPUs use faster adder designs; gates also build multiplexers, flip-flops and decoders.

## Key terms

- **Logic gate:** A circuit computing a Boolean function.
- **Truth table:** A table of outputs for all input combinations.
- **Full adder:** Adds two bits and a carry in, giving a sum and a carry out.
- **Ripple-carry adder:** Full adders chained through their carries.
- **Carry flag / overflow flag:** CPU signals for unsigned and signed overflow.
- **Flip-flop:** A circuit that stores one bit.
