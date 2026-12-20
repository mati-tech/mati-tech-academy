---
title: Boolean algebra
module: 2
position: 2
minutes: 30
objectives:
  - "Apply Boolean laws and De Morgan's theorems"
  - Simplify expressions algebraically
  - Write sum-of-products and product-of-sums forms
skills: [digital-logic-design]
sources:
  - title: "All About Circuits: Boolean algebra"
    url: https://www.allaboutcircuits.com/textbook/digital/chpt-7/introduction-boolean-algebra/
  - title: "Wikipedia: De Morgan's laws"
    url: https://en.wikipedia.org/wiki/De_Morgan%27s_laws
---

## Why this matters

A circuit drawn straight from a description often uses more gates than it needs. **Boolean algebra** lets you rewrite an expression into a simpler, equivalent one: fewer gates means a cheaper, faster, lower-power circuit. The same rules simplify `if` conditions in code.

## The laws

Notation: `·` is AND, `+` is OR, `'` is NOT.

| Law | AND form | OR form |
|---|---|---|
| Identity | A·1 = A | A + 0 = A |
| Null | A·0 = 0 | A + 1 = 1 |
| Idempotent | A·A = A | A + A = A |
| Complement | A·A' = 0 | A + A' = 1 |
| Commutative | A·B = B·A | A + B = B + A |
| Distributive | A·(B + C) = A·B + A·C | A + B·C = (A + B)·(A + C) |
| Absorption | A·(A + B) = A | A + A·B = A |
| De Morgan | (A·B)' = A' + B' | (A + B)' = A'·B' |

Double negation: (A')' = A. Note that A + B·C = (A + B)·(A + C) is true in Boolean algebra though not in ordinary arithmetic.

**De Morgan in words:** break the bar and change the operator. "Not (hungry and tired)" equals "not hungry or not tired".

## Simplifying step by step

Simplify Y = A·B + A·B' + A'·B:

1. A·B + A·B' = A·(B + B') = A·1 = A
2. Y = A + A'·B
3. A + A'·B = (A + A')·(A + B) = A + B (distributive OR form)

So Y = A + B: one gate instead of five. A program can confirm two expressions are equal by checking every row:

```python
from itertools import product

def equivalent(f, g, n):
    return all(f(*v) == g(*v) for v in product([0, 1], repeat=n))

NOT = lambda x: 1 - x
original = lambda a, b: (a & b) | (a & NOT(b)) | (NOT(a) & b)
simplified = lambda a, b: a | b
print("A·B + A·B' + A'·B == A + B:", equivalent(original, simplified, 2))

lhs = lambda a, b, c: NOT(a & b & c)                       # De Morgan with three variables
rhs = lambda a, b, c: NOT(a) | NOT(b) | NOT(c)
print("(ABC)' == A' + B' + C':", equivalent(lhs, rhs, 3))

wrong = lambda a, b: NOT(a) & NOT(b)                       # a common mistake for (A·B)'
print("(AB)' == A'·B':", equivalent(lambda a, b: NOT(a & b), wrong, 2))
```

```text
A·B + A·B' + A'·B == A + B: True
(ABC)' == A' + B' + C': True
(AB)' == A'·B': False
```

## Canonical forms

Every function can be written straight from its truth table:

- **Sum of products (SOP)**: OR together one AND term (a **minterm**) for each row where the output is 1. For the alarm Y = A·(D + W), the rows 101, 110 and 111 give Y = A·D'·W + A·D·W' + A·D·W, written Σm(5, 6, 7).
- **Product of sums (POS)**: AND together one OR term (a **maxterm**) for each row where the output is 0.

SOP maps directly to AND gates feeding an OR gate, or to two levels of NAND gates. The canonical form is rarely minimal; simplify it with algebra or, more reliably, with Karnaugh maps (next lesson).

## Common mistakes

- **Applying De Morgan without changing the operator**: (A·B)' is not A'·B'.
- **Using ordinary algebra rules** that don't hold, or missing ones that do (A + A = A).
- **Losing a term** during simplification: always check equivalence with a truth table.
- **Confusing minterms and maxterms.**

## Try it

Simplify Y = (A + B)·(A + B') and Y = (A' + B')'.

Possible answer: (A + B)·(A + B') = A + B·B' = A + 0 = A. (A' + B')' = A''·B'' = A·B by De Morgan.

## Summary

- Boolean laws (identity, complement, distributive, absorption, De Morgan) rewrite expressions into simpler equivalent ones.
- Check simplifications by comparing truth tables.
- Any function can be written as a sum of minterms or a product of maxterms.

## Key terms

- **Boolean algebra:** Algebra of values 0 and 1 with AND, OR and NOT.
- **De Morgan's theorems:** (A·B)' = A' + B' and (A + B)' = A'·B'.
- **Minterm:** An AND term that is 1 for exactly one input combination.
- **Sum of products (SOP):** An OR of AND terms.
- **Product of sums (POS):** An AND of OR terms.
