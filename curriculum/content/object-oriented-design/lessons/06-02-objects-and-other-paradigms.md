---
title: Objects and other paradigms
module: 6
position: 2
minutes: 30
objectives:
  - Combine OO with functional techniques
  - Know when data-oriented design fits better
  - Choose immutability
skills: [oo-modelling]
sources:
  - title: "Python docs: functional programming HOWTO"
    url: https://docs.python.org/3/howto/functional.html
  - title: "Wikipedia: Data-oriented design"
    url: https://en.wikipedia.org/wiki/Data-oriented_design
  - title: "Wikipedia: Entity component system"
    url: https://en.wikipedia.org/wiki/Entity_component_system
---

## Why this matters

Object-oriented design is a powerful tool, not the only one. Modern languages (Kotlin, C#, Java, Python, TypeScript, Swift, Rust) mix paradigms, and the best designs use each where it fits: objects for modelling behaviour and boundaries, functions and immutable data for transformations, data-oriented layouts for performance-critical processing.

## Functional techniques in OO code

- **Immutability**: value objects, `frozen=True` dataclasses, Kotlin `val` and data classes, Java records, C# records. Immutable objects are thread-safe, easy to reason about and safe to share.
- **Pure functions** for calculations (the functional core of lesson 5.2).
- **Higher-order functions**: strategies as functions, `map`, `filter`, `sorted(key=...)`.
- **Algebraic data types and pattern matching**: sealed hierarchies with `match` (Kotlin `when`, Java switch patterns, Python `match`) for closed sets of cases such as `Result = Ok | Err`, or events.

```python
from dataclasses import dataclass, replace
from functools import reduce

# Events as immutable data; state as an immutable value; behaviour as a pure fold
@dataclass(frozen=True)
class Deposited:  amount: int
@dataclass(frozen=True)
class Withdrawn:  amount: int
@dataclass(frozen=True)
class Frozen:     reason: str

@dataclass(frozen=True)
class AccountState:
    balance: int = 0
    frozen: bool = False
    note: str = ""

def apply(state: AccountState, event) -> AccountState:
    match event:
        case Deposited(amount):  return replace(state, balance=state.balance + amount)
        case Withdrawn(amount):  return replace(state, balance=state.balance - amount)
        case Frozen(reason):     return replace(state, frozen=True, note=reason)
        case _: raise TypeError(f"unknown event {event!r}")

history = [Deposited(1000), Withdrawn(300), Deposited(250), Frozen("suspicious login")]
final = reduce(apply, history, AccountState())
print(final)
print("state after first two events:", reduce(apply, history[:2], AccountState()))
```

```text
AccountState(balance=950, frozen=True, note='suspicious login')
state after first two events: AccountState(balance=700, frozen=False, note='')
```

This is the core idea of **event sourcing**: state is derived by folding events, so you can rebuild any past state and audit every change.

## Data-oriented design

OO often groups data by entity (an array of objects, each with position, velocity, health). CPUs are fastest when processing **contiguous arrays of the same field** (cache-friendly, vectorisable). **Data-oriented design** organises data by how it's processed ("structure of arrays"), and **entity component systems** (ECS: Unity DOTS, Bevy, Flecs) separate entities (IDs), components (plain data) and systems (functions over components). NumPy and pandas use the same principle: operate on whole columns.

Use it for performance-critical, high-volume processing: simulations, games, analytics. For business rules with rich invariants, objects usually communicate intent better.

## Choosing

| Situation | Good fit |
|---|---|
| Rich domain rules, invariants, varied behaviour | OO: entities, value objects, polymorphism |
| Data transformations, pipelines, calculations | Functional: pure functions, immutable data |
| Closed set of cases with many operations | Algebraic data types + pattern matching |
| Huge homogeneous data sets, tight loops | Data-oriented / columnar |
| Integration with frameworks | Whatever the framework expects, behind adapters |

## Common mistakes

- **Forcing everything into classes** (`StringUtilsHelperManager`) when a function would do.
- **Shared mutable state** across threads.
- **Deep object graphs** for bulk numeric work.
- **Paradigm dogma**: rewriting working code just to be "more functional" or "more OO".

## Try it

An analytics module computes daily statistics over 50 million click events and also enforces rules about which customers may see which reports. How would you combine paradigms?

Possible answer: store and process clicks in columnar form (Parquet, pandas or Polars, SQL aggregations) with pure transformation functions: data-oriented and functional. Model access rules with objects (`ReportAccessPolicy`, `Customer`, `Role`) whose invariants and variations benefit from OO, behind a small port that the reporting pipeline calls once per request.

## Summary

- Combine OO with functional techniques: immutability, pure functions, higher-order functions and pattern matching.
- Event folds derive state from immutable events; data-oriented design organises data for processing speed.
- Choose the paradigm per problem: objects for rich behaviour, functions for transformations, columns for bulk data.

## Key terms

- **Immutability:** Objects that can't change after creation.
- **Pure function:** Same output for the same input, with no side effects.
- **Algebraic data type:** A type defined as a closed set of variants.
- **Event sourcing:** Storing events and deriving state from them.
- **Data-oriented design:** Organising data around how it is processed.
- **Entity component system:** Entities as IDs, components as data, systems as processing functions.
