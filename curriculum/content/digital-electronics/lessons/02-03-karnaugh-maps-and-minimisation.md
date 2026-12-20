---
title: Karnaugh maps and minimisation
module: 2
position: 3
minutes: 30
objectives:
  - Simplify functions of up to four variables with K-maps
  - "Use don't-care conditions"
  - Recognise hazards
skills: [digital-logic-design]
sources:
  - title: "All About Circuits: Karnaugh mapping"
    url: https://www.allaboutcircuits.com/textbook/digital/chpt-8/introduction-to-karnaugh-mapping/
  - title: "Wikipedia: Karnaugh map"
    url: https://en.wikipedia.org/wiki/Karnaugh_map
---

## Why this matters

Algebraic simplification depends on spotting the right step. A **Karnaugh map** (K-map) turns minimisation into a visual puzzle you can solve reliably for up to four variables. You'll use it for small control logic and decoders, and to understand what synthesis tools do automatically for larger designs.

## Building a K-map

A K-map is a truth table arranged as a grid whose rows and columns follow **Gray code** order (00, 01, 11, 10), so neighbouring cells differ by one variable. The edges wrap around.

For four variables A, B (rows) and C, D (columns), the cell for each minterm is:

```text
          CD=00  CD=01  CD=11  CD=10
AB=00       0      1      3      2
AB=01       4      5      7      6
AB=11      12     13     15     14
AB=10       8      9     11     10
```

## Grouping rules

1. Group adjacent 1s in rectangles of 1, 2, 4, 8 or 16 cells (powers of two).
2. Make groups as **large** as possible, and use as **few** groups as possible.
3. Groups may overlap and wrap around edges (the four corners are adjacent).
4. Each group becomes one product term: keep only the variables that don't change inside it.

## Worked example

Simplify F(A, B, C, D) = Σm(0, 2, 5, 7, 8, 10, 13, 15).

```text
          CD=00  CD=01  CD=11  CD=10
AB=00       1      0      0      1
AB=01       0      1      1      0
AB=11       0      1      1      0
AB=10       1      0      0      1
```

- The four corners (0, 2, 8, 10) form a group where B = 0 and D = 0: term **B'·D'**.
- The middle square (5, 7, 13, 15) has B = 1 and D = 1: term **B·D**.

So F = B'·D' + B·D, which is (B ⊕ D)'. Eight minterms became two terms. A quick check:

```python
from itertools import product
minterms = {0, 2, 5, 7, 8, 10, 13, 15}
def original(a, b, c, d): return int((a * 8 + b * 4 + c * 2 + d) in minterms)
def simplified(a, b, c, d): return ((1 - b) & (1 - d)) | (b & d)
print(all(original(*v) == simplified(*v) for v in product([0, 1], repeat=4)))
```

```text
True
```

## Don't-care conditions

Some input combinations never happen. A BCD digit uses only 0–9, so 10–15 are **don't cares** (marked X). You may treat each X as 1 or 0, whichever makes bigger groups. For example, a segment decoder can become much simpler by using the six unused codes.

## Hazards

A **static hazard** is a brief glitch on an output that should stay constant, caused when the input moves between two groups that don't overlap and one path is slower. Adding a redundant group covering the transition removes it. Hazards matter in asynchronous logic; in clocked designs, outputs are sampled after they settle.

## Beyond four variables

Five- and six-variable K-maps exist but are awkward. Larger problems use the **Quine–McCluskey** algorithm or, in practice, synthesis tools (Yosys, Vivado, Quartus) that optimise millions of gates.

## Common mistakes

- **Using binary order** (00, 01, 10, 11) instead of Gray order, breaking adjacency.
- **Groups of 3 or 6 cells**: only powers of two are allowed.
- **Missing wrap-around** groups across edges and corners.
- **Too many small groups**, giving a correct but non-minimal result.

## Try it

Simplify F(A, B, C) = Σm(1, 3, 5, 7) with a K-map.

Possible answer: all four 1s are where C = 1, so F = C.

## Summary

- K-maps arrange truth tables in Gray order so adjacent cells differ by one variable.
- Group 1s in the largest possible power-of-two rectangles, including wrap-around, to get minimal SOP.
- Use don't cares to simplify further, and add redundant groups to remove hazards.

## Key terms

- **Karnaugh map:** A grid form of a truth table for visual simplification.
- **Prime implicant:** A group that can't be made larger.
- **Don't care:** An input combination whose output doesn't matter.
- **Static hazard:** A momentary glitch on an output that should not change.
- **Minimal SOP:** A sum of products with the fewest terms and literals.
