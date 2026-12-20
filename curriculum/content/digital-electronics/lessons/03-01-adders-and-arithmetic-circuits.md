---
title: Adders and arithmetic circuits
module: 3
position: 1
minutes: 30
objectives:
  - Design half and full adders
  - Build ripple-carry adders and subtractors
  - Detect overflow
skills: [digital-logic-design]
sources:
  - title: "All About Circuits: Binary addition and adders"
    url: https://www.allaboutcircuits.com/textbook/digital/chpt-9/half-adder/
  - title: "Wikipedia: Adder (electronics)"
    url: https://en.wikipedia.org/wiki/Adder_(electronics)
---

## Why this matters

Addition is the core of a CPU's **ALU** (arithmetic logic unit): it's used for arithmetic, address calculation, loop counters and comparisons. Building an adder from gates shows how logic becomes computation, and why carry speed limits clock frequency.

## Half adder and full adder

Adding two bits gives a **sum** and a **carry**:

- **Half adder**: S = A ⊕ B, C = A·B. It can't accept a carry in.
- **Full adder**: adds A, B and a carry in (Cin). S = A ⊕ B ⊕ Cin and Cout = A·B + Cin·(A ⊕ B). It's built from two half adders and an OR gate.

## Ripple-carry adder

Chain n full adders, each carry out feeding the next carry in, to add n-bit numbers. This simulation builds an 8-bit adder from gate functions:

```python
def full_adder(a, b, cin):
    s = a ^ b ^ cin
    cout = (a & b) | (cin & (a ^ b))
    return s, cout

def to_bits(n, width): return [(n >> i) & 1 for i in range(width)]          # LSB first
def from_bits(bits): return sum(b << i for i, b in enumerate(bits))

def ripple_add(x, y, width=8, cin=0):
    carry, out = cin, []
    for a, b in zip(to_bits(x, width), to_bits(y, width)):
        s, carry = full_adder(a, b, carry)
        out.append(s)
    return from_bits(out), carry

def subtract(x, y, width=8):                    # x - y = x + (NOT y) + 1
    inverted = (~y) & (2**width - 1)
    return ripple_add(x, inverted, width, cin=1)

def signed(v, width=8): return v - 2**width if v >> (width - 1) else v

for x, y in [(23, 42), (200, 100), (100, 50)]:
    s, c = ripple_add(x, y)
    v = signed(x) >= 0 and signed(y) >= 0 and signed(s) < 0       # signed overflow: positive + positive = negative
    print(f"{x:3} + {y:3} = {s:3} carry={c} signed_overflow={v}")
d, _ = subtract(42, 23)
print("42 - 23 =", d)
d, _ = subtract(23, 42)
print("23 - 42 =", signed(d), "(as signed)")
```

```text
 23 +  42 =  65 carry=0 signed_overflow=False
200 + 100 =  44 carry=1 signed_overflow=False
100 +  50 = 150 carry=0 signed_overflow=True
42 - 23 = 19
23 - 42 = -19 (as signed)
```

Two different "overflows":

- **Carry out = 1** means an **unsigned** result didn't fit (200 + 100 = 300 > 255, giving 44).
- **Signed overflow** happens when adding two numbers of the same sign gives the opposite sign (100 + 50 = 150 > 127, read as −106). Hardware detects it as V = Cin(MSB) ⊕ Cout(MSB).

CPUs store these as status **flags** (carry C and overflow V), which is how `if (a < b)` and checked arithmetic work.

## Subtraction

Using two's complement, A − B = A + B' + 1: invert B with XOR gates and set the first carry in to 1. One circuit does both, controlled by a single "subtract" signal feeding the XOR gates and Cin.

## Speed: carry propagation

In a ripple-carry adder, the top bit waits for the carry to pass through every stage. With a 0.1 ns delay per stage, a 64-bit adder needs about 6.4 ns, limiting the clock to about 150 MHz. Faster designs such as the **carry-lookahead** adder compute carries in parallel from **generate** (G = A·B) and **propagate** (P = A ⊕ B) signals, at the cost of more gates.

## Common mistakes

- **Confusing carry with signed overflow.**
- **Forgetting carry in = 1** when subtracting.
- **Mixing bit order** (LSB first vs MSB first) between stages.
- **Ignoring carry delay** in timing estimates.

## Try it

Add 0110 + 0111 by hand with a 4-bit ripple-carry adder. What are the sum and carry, and is there signed overflow?

Possible answer: 6 + 7 = 13 = `1101` with carry out 0. Signed 4-bit range is −8 to 7, and two positives gave a negative-looking result (top bit 1), so there's signed overflow.

## Summary

- A full adder adds three bits; chaining them gives a ripple-carry adder.
- Subtraction adds the inverted operand plus one; one circuit does both.
- Carry out flags unsigned overflow; same-sign inputs with a different-sign result flag signed overflow; carry delay limits speed.

## Key terms

- **Half adder:** Adds two bits, producing sum and carry.
- **Full adder:** Adds two bits and a carry in.
- **Ripple-carry adder:** Full adders chained through their carries.
- **Carry-lookahead adder:** An adder computing carries in parallel.
- **ALU:** The arithmetic logic unit of a processor.
- **Status flags:** Bits recording carry, overflow, zero and sign.
