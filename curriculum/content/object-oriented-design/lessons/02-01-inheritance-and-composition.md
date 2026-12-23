---
title: Inheritance and composition
module: 2
position: 1
minutes: 30
objectives:
  - Use inheritance for true is-a relationships
  - Prefer composition for reuse
  - Recognise fragile base classes
skills: [oo-modelling]
sources:
  - title: "Wikipedia: Composition over inheritance"
    url: https://en.wikipedia.org/wiki/Composition_over_inheritance
  - title: "Wikipedia: Fragile base class"
    url: https://en.wikipedia.org/wiki/Fragile_base_class
  - title: "Python docs: inheritance"
    url: https://docs.python.org/3/tutorial/classes.html#inheritance
---

## Why this matters

Inheritance is often the first tool beginners reach for to reuse code, and deep inheritance trees are one of the most common causes of rigid, surprising object-oriented code. Knowing when to inherit and when to **compose** objects is one of the most practical design skills.

## Inheritance

A subclass **is a** kind of its superclass: it inherits interface and implementation and can override behaviour. Inheritance is good when:

- the subtype is truly substitutable for the base everywhere (lesson 3.2);
- the hierarchy is shallow and stable;
- you're implementing an interface or framework hook (`class MyView(View)`).

## Problems with inheritance for reuse

- **Tight coupling**: the subclass depends on the parent's implementation details, not just its interface.
- **Fragile base class**: a change in the parent breaks subclasses in unexpected ways.
- **Combinatorial explosion**: features that vary independently (format × delivery) produce many subclasses.
- **Inappropriate inheritance**: `Stack(list)` exposes `insert` and `sort`, letting callers break stack behaviour.

```python
class InstrumentedSet(set):                        # inherit to count additions
    def __init__(self, *a):
        super().__init__(*a); self.added = 0
    def add(self, x):
        self.added += 1; super().add(x)
    def update(self, items):
        for x in items: self.add(x)                # we assume update() needs our help...

s = InstrumentedSet()
s.add("a"); s.update(["b", "c"]); s |= {"d", "e"}  # ...but |= uses set's C code, bypassing add()
print("inherited: counted", s.added, "of", len(s), "added items")

class CountingSet:                                 # compose: wrap a set and expose only what we choose
    def __init__(self):
        self._items, self.added = set(), 0
    def add(self, x):
        self.added += 1; self._items.add(x)
    def update(self, items):
        for x in items: self.add(x)
    def __len__(self): return len(self._items)
    def __contains__(self, x): return x in self._items

c = CountingSet()
c.add("a"); c.update(["b", "c", "d", "e"])
print("composed: counted", c.added, "of", len(c), "added items")
```

```text
inherited: counted 3 of 5 added items
composed: counted 5 of 5 added items
```

The inheriting version silently miscounts because it depends on **how** the parent's methods are implemented. The composed version controls its whole interface.

## Composition

**Composition** builds behaviour by holding other objects and delegating to them ("has a" or "uses a"). Benefits:

- depends only on the collaborator's **public interface**;
- collaborators can be **swapped** at runtime or in tests;
- independent variations combine without new classes: a `Report` has a `formatter` (PDF, HTML) and a `delivery` (email, S3): 2 + 2 classes instead of 2 × 2 subclasses.

"Favour object composition over class inheritance" (Gang of Four).

## Guidelines

- Inherit from **interfaces or abstract classes** designed for extension; be cautious extending concrete classes you don't own.
- Keep hierarchies **shallow** (two or three levels).
- Use composition for **code reuse**; use inheritance for **type relationships**.
- Kotlin classes are final by default, and C# encourages `sealed`: design for inheritance or prohibit it.
- Mixins (small classes adding one capability) can work in Python, but use them sparingly.

## Common mistakes

- **Inheriting to reuse a few methods** (`Employee(Person, DatabaseConnection)`).
- **Deep hierarchies** like `Animal → Mammal → Dog → ServiceDog → GuideDog` with behaviour spread across levels.
- **Subclasses that disable parent behaviour** (`raise NotImplementedError` in an override).
- **Inheriting from built-in collections** to change behaviour.

## Try it

Notifications can be sent by email, SMS or Telegram, and each can be immediate or batched daily. Show why inheritance struggles and how composition solves it.

Possible answer: inheritance needs a subclass per combination (`ImmediateEmailNotifier`, `BatchedSmsNotifier`, ...: 6 classes, growing with every new channel or schedule). With composition, a `Notifier` holds a `channel` (Email, Sms, Telegram) and a `schedule` (Immediate, DailyBatch): 3 + 2 small classes, combined freely and tested separately.

## Summary

- Inheritance models true, substitutable is-a relationships; keep hierarchies shallow and designed for extension.
- Inheriting for reuse couples subclasses to parent implementation details (fragile base classes).
- Composition delegates to collaborators through interfaces, allowing swapping and independent variation.

## Key terms

- **Inheritance:** Deriving a class from another, inheriting interface and implementation.
- **Composition:** Building objects that hold and delegate to other objects.
- **Delegation:** Forwarding work to a collaborator.
- **Fragile base class:** A parent whose changes break subclasses.
- **Mixin:** A small class providing one capability to combine with others.
