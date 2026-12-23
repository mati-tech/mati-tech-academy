---
title: Polymorphism
module: 2
position: 2
minutes: 30
objectives:
  - Replace conditionals with polymorphism
  - Use duck typing and protocols
  - Apply double dispatch where needed
skills: [oo-modelling]
sources:
  - title: "Refactoring.com: Replace Conditional with Polymorphism"
    url: https://refactoring.com/catalog/replaceConditionalWithPolymorphism.html
  - title: "Python docs: functools.singledispatch"
    url: https://docs.python.org/3/library/functools.html#functools.singledispatch
  - title: "Wikipedia: Double dispatch"
    url: https://en.wikipedia.org/wiki/Double_dispatch
---

## Why this matters

When the same `if type == ...` chain appears in five places, adding a new type means finding and editing all five, and missing one is a bug. **Polymorphism** lets one call do the right thing for each type, so new types are added in one place.

## Kinds of polymorphism

- **Subtype polymorphism**: objects of different classes share an interface; the call is dispatched to the right implementation at runtime.
- **Duck typing** (Python, JavaScript) and **structural typing** (Go interfaces, TypeScript, Python protocols): anything with the right methods works.
- **Parametric polymorphism**: generics (`List<T>`, `list[T]`).
- **Ad-hoc polymorphism**: overloading and single dispatch on argument type.

## Replace conditional with polymorphism

```python
from dataclasses import dataclass
from math import pi

# Before: every operation switches on a type code
def area(shape):
    if shape["kind"] == "circle": return pi * shape["r"] ** 2
    if shape["kind"] == "rect": return shape["w"] * shape["h"]
    raise ValueError(shape["kind"])
def perimeter(shape):
    if shape["kind"] == "circle": return 2 * pi * shape["r"]
    if shape["kind"] == "rect": return 2 * (shape["w"] + shape["h"])
    raise ValueError(shape["kind"])          # and again in draw(), to_svg(), ...

# After: each shape knows its own behaviour
@dataclass
class Circle:
    r: float
    def area(self): return pi * self.r ** 2
    def perimeter(self): return 2 * pi * self.r

@dataclass
class Rect:
    w: float; h: float
    def area(self): return self.w * self.h
    def perimeter(self): return 2 * (self.w + self.h)

@dataclass
class Triangle:                               # new type: one new class, no edits elsewhere
    a: float; b: float; c: float
    def perimeter(self): return self.a + self.b + self.c
    def area(self):
        s = self.perimeter() / 2
        return (s * (s - self.a) * (s - self.b) * (s - self.c)) ** 0.5

print(area({"kind": "rect", "w": 3, "h": 4}), perimeter({"kind": "circle", "r": 1}))
for shape in [Circle(1), Rect(3, 4), Triangle(3, 4, 5)]:
    print(f"{type(shape).__name__:8} area {shape.area():6.2f}  perimeter {shape.perimeter():6.2f}")
```

```text
12 6.283185307179586
Circle   area   3.14  perimeter   6.28
Rect     area  12.00  perimeter  14.00
Triangle area   6.00  perimeter  12.00
```

## The expression problem

Polymorphism makes adding **types** easy but adding **operations** harder (every class needs the new method). Conditionals (or pattern matching over a closed set of types) make adding operations easy and types harder. Choose based on what changes more often:

- many shape types, few operations → polymorphic methods;
- fixed set of node types (an expression tree, a compiler AST), many operations (print, evaluate, optimise) → **visitor** pattern, `match` statements over sealed types (Kotlin `sealed`, Java sealed interfaces and records, Python `match`), or `singledispatch`.

## Double dispatch

Sometimes behaviour depends on the types of **two** objects: collisions between `Asteroid` and `Ship`, or pricing that depends on customer type and product type. Most OO languages dispatch on one object only. Options: the **visitor** pattern (call back with `visit_x(self)`), a dispatch table keyed by `(type(a), type(b))`, or languages with multiple dispatch (Julia, Common Lisp CLOS).

## Common mistakes

- **Type checks scattered** through code (`isinstance`, `type ==`, string type codes).
- **Polymorphism for two cases that never change**: a simple `if` is fine.
- **Forcing every operation into classes** when operations change more than types.
- **Overriding to do nothing** (a sign the abstraction is wrong).

## Try it

An invoicing system computes tax with `if country == "RU": ... elif country == "KZ": ... elif country == "AM": ...` in the price calculation, PDF generation and reporting. Redesign it.

Possible answer: introduce a `TaxPolicy` interface with `tax_for(line)` and `label()`, and implementations `RussianVat`, `KazakhVat`, `ArmenianVat`, selected once by a factory (lesson 4.1) from the customer's country. Price calculation, PDFs and reports call the policy; adding a country means one new class and one registry entry.

## Summary

- Polymorphism lets one call behave correctly for each type, replacing repeated type conditionals.
- Polymorphic methods make new types easy; pattern matching or visitors make new operations easy: choose by what changes.
- Double dispatch handles behaviour depending on two types, via visitors or dispatch tables.

## Key terms

- **Polymorphism:** One interface, many implementations chosen at runtime.
- **Duck typing:** Using any object with the right methods, regardless of class.
- **Expression problem:** The trade-off between adding types and adding operations.
- **Double dispatch:** Choosing behaviour by the runtime types of two objects.
- **Sealed type:** A type with a fixed, known set of subtypes.
