---
title: Liskov substitution and interface segregation
module: 3
position: 2
minutes: 30
objectives:
  - Design substitutable subtypes
  - Spot LSP violations
  - Split fat interfaces
skills: [solid-design-principles]
sources:
  - title: "Wikipedia: Liskov substitution principle"
    url: https://en.wikipedia.org/wiki/Liskov_substitution_principle
  - title: "Wikipedia: Interface segregation principle"
    url: https://en.wikipedia.org/wiki/Interface_segregation_principle
  - title: "Barbara Liskov and Jeannette Wing: A behavioral notion of subtyping (1994)"
    url: https://doi.org/10.1145/197320.197383
---

## Why this matters

Polymorphism only works if every implementation behaves the way clients expect. A subclass that throws where the parent didn't, or silently changes meaning, turns every polymorphic call into a potential bug. Fat interfaces force classes to implement methods they can't support, which is often how such subclasses appear.

## Liskov substitution principle (LSP)

Objects of a subtype must be usable wherever the base type is expected **without breaking the program's correctness**. Behaviourally, a subtype:

- must not **strengthen preconditions** (accept less than the parent);
- must not **weaken postconditions** (promise less);
- must **preserve invariants** of the parent;
- must not throw new kinds of exceptions clients don't expect.

The classic example: is a square a rectangle?

```python
class Rectangle:
    def __init__(self, w, h): self._w, self._h = w, h
    def set_width(self, w): self._w = w
    def set_height(self, h): self._h = h
    def area(self): return self._w * self._h

class Square(Rectangle):                       # mathematically a square is a rectangle...
    def __init__(self, side): super().__init__(side, side)
    def set_width(self, w): self._w = self._h = w
    def set_height(self, h): self._w = self._h = h

def stretch(rect: Rectangle):                  # client code written for rectangles
    rect.set_width(5); rect.set_height(4)
    assert rect.area() == 20, f"expected 20, got {rect.area()}"
    return "ok"

print("Rectangle:", stretch(Rectangle(1, 1)))
try:
    print("Square:", stretch(Square(1)))
except AssertionError as e:
    print("Square: LSP violated:", e)
```

```text
Rectangle: ok
Square: LSP violated: expected 20, got 16
```

A *mutable* square can't keep the rectangle's promise that width and height change independently. Fixes: make shapes **immutable** (then a square really is a rectangle), or don't relate them by inheritance (both implement a `Shape` with `area()`).

Other common violations: a `ReadOnlyList` subclass of `List` that throws on `add`; a `CachedRepository` that returns stale data where the contract promised fresh; overriding `equals` inconsistently.

## Interface segregation principle (ISP)

"Clients should not be forced to depend on methods they do not use." Prefer several small, client-specific interfaces over one large one.

```text
# Fat interface
class Printer:  print(doc), scan(doc), fax(doc), staple(doc)
class SimplePrinter(Printer): scan → raise NotImplementedError   # LSP violation waiting to happen

# Segregated
class Prints:   print(doc)
class Scans:    scan(doc)
class Faxes:    fax(doc)
class SimplePrinter(Prints)
class OfficeMachine(Prints, Scans, Faxes)
def print_invoices(printer: Prints): ...                            # depends only on what it uses
```

Benefits: implementations stay honest, clients are decoupled from changes to methods they don't use, and test fakes are tiny. Role interfaces like Java's `Comparable`, `Closeable` and Python's `Iterable`, `Sized` follow ISP.

## Common mistakes

- **"Is-a" from real-world taxonomy** instead of from behaviour (square/rectangle, penguin/bird that can't fly).
- **Overrides that throw `NotImplementedError`** or do nothing.
- **Subtypes that change units or meaning** (a subclass returning cents where the parent returned roubles).
- **One interface per class** listing all its methods ("header interfaces").

## Try it

A `Bird` base class has `fly()`. You need to add `Penguin`. What do you do?

Possible answer: don't make `Penguin.fly()` throw; that breaks every client that flies birds. Split behaviour: `Bird` keeps common things (`eat`, `lay_egg`), and a separate `Flying` interface (or `FlyingBird` abstraction) has `fly()`. Code that needs flying asks for `Flying`; penguins implement `Swimming` instead.

## Summary

- LSP: subtypes must honour the base type's contract (preconditions, postconditions, invariants, exceptions).
- Inheritance from real-world taxonomy often violates LSP; base it on behaviour, or use immutability or composition.
- ISP: split fat interfaces into small, client-focused role interfaces so implementations stay honest.

## Key terms

- **Liskov substitution principle:** Subtypes must be substitutable for their base types.
- **Precondition / postcondition:** What a method requires / guarantees.
- **Interface segregation principle:** Clients shouldn't depend on methods they don't use.
- **Role interface:** A small interface describing one capability.
- **Fat interface:** An interface with many unrelated methods.
