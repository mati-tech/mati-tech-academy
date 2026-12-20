---
title: Logic gates and truth tables
module: 2
position: 1
minutes: 30
objectives:
  - Describe AND, OR, NOT, NAND, NOR, XOR and XNOR
  - Write truth tables for circuits
  - Build any function from NAND gates
skills: [digital-logic-design]
sources:
  - title: "All About Circuits: Logic gates"
    url: https://www.allaboutcircuits.com/textbook/digital/chpt-3/digital-signals-gates/
  - title: "Nand2Tetris project 1: Boolean logic"
    url: https://www.nand2tetris.org/project01
---

## Why this matters

Gates are the words of digital hardware. Every adder, multiplexer, CPU and FPGA is built from a handful of gate types, and a **truth table** is the complete, unambiguous description of what a circuit does.

## The seven basic gates

| Gate | Expression | Output is 1 when… |
|---|---|---|
| NOT | Y = A' (or ¬A) | A is 0 |
| AND | Y = A·B | All inputs are 1 |
| OR | Y = A + B | Any input is 1 |
| NAND | Y = (A·B)' | Not all inputs are 1 |
| NOR | Y = (A + B)' | All inputs are 0 |
| XOR | Y = A ⊕ B | Inputs differ (odd number of 1s) |
| XNOR | Y = (A ⊕ B)' | Inputs are equal |

On schematics, AND has a flat back and round front, OR has a curved back and pointed front, XOR adds an extra curve, and a small **bubble** on an output means inversion (NAND, NOR, NOT).

## Truth tables

A circuit with n inputs has 2ⁿ rows. This code prints the table for an alarm that sounds when the system is armed (A) and either a door (D) or a window (W) is open: Y = A·(D + W).

```python
from itertools import product

def alarm(a, d, w):
    return a & (d | w)

print("A D W | Y")
for a, d, w in product([0, 1], repeat=3):
    print(f"{a} {d} {w} | {alarm(a, d, w)}")

gates = {"AND": lambda a, b: a & b, "OR": lambda a, b: a | b, "NAND": lambda a, b: 1 - (a & b),
         "NOR": lambda a, b: 1 - (a | b), "XOR": lambda a, b: a ^ b, "XNOR": lambda a, b: 1 - (a ^ b)}
print("\nA B | " + " ".join(f"{g:>4}" for g in gates))
for a, b in product([0, 1], repeat=2):
    print(f"{a} {b} | " + " ".join(f"{f(a, b):>4}" for f in gates.values()))
```

```text
A D W | Y
0 0 0 | 0
0 0 1 | 0
0 1 0 | 0
0 1 1 | 0
1 0 0 | 0
1 0 1 | 1
1 1 0 | 1
1 1 1 | 1

A B |  AND   OR NAND  NOR  XOR XNOR
0 0 |    0    0    1    1    0    1
0 1 |    0    1    1    0    1    0
1 0 |    0    1    1    0    1    0
1 1 |    1    1    0    0    0    1
```

## NAND is universal

Any Boolean function can be built from NAND gates alone (and also from NOR alone). This matters because NAND is the cheapest gate in CMOS and chips are often built mostly from it.

```python
from itertools import product
def nand(a, b): return 1 - (a & b)
def not_(a): return nand(a, a)
def and_(a, b): return not_(nand(a, b))
def or_(a, b): return nand(not_(a), not_(b))           # De Morgan
def xor(a, b):
    n = nand(a, b)
    return nand(nand(a, n), nand(b, n))                 # 4 NAND gates

ok = all(and_(a, b) == (a & b) and or_(a, b) == (a | b) and xor(a, b) == (a ^ b)
         for a, b in product([0, 1], repeat=2))
print("NAND-only AND, OR and XOR correct:", ok)
```

```text
NAND-only AND, OR and XOR correct: True
```

## Real gate chips

The 74HC series packages gates in chips: the **74HC00** has four 2-input NAND gates, 74HC02 four NOR, 74HC04 six NOT, 74HC08 four AND, 74HC32 four OR and 74HC86 four XOR. Each needs power (VCC) and ground pins, and **unused inputs must be tied** high or low, never left floating.

## Common mistakes

- **Mixing up OR and XOR**: OR is 1 when both inputs are 1; XOR is 0.
- **Missing rows** in truth tables; count 2ⁿ.
- **Forgetting the bubble** when reading NAND/NOR symbols.
- **Floating inputs** on real chips, causing random behaviour.

## Try it

A car beeps (Y = 1) if the engine is on (E) and the seat belt is not fastened (B), or if the door is open (D) while the engine is on. Write the expression and the number of truth-table rows.

Possible answer: Y = E·B' + E·D = E·(B' + D). Three inputs, so 8 rows.

## Summary

- Seven gates (NOT, AND, OR, NAND, NOR, XOR, XNOR) cover all basic logic.
- Truth tables list every input combination: 2ⁿ rows for n inputs.
- NAND (or NOR) alone can build any function; 74HC chips package gates for real circuits.

## Key terms

- **Logic gate:** A circuit implementing a Boolean function.
- **Truth table:** A table of outputs for every input combination.
- **Inversion bubble:** A circle on a symbol meaning NOT.
- **Universal gate:** A gate type that can build any function (NAND, NOR).
- **Floating input:** An unconnected input with an undefined value.
