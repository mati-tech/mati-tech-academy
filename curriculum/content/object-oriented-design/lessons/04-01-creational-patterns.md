---
title: Creational patterns
module: 4
position: 1
minutes: 30
objectives:
  - Use factory methods and abstract factories
  - Build complex objects with a builder
  - Know the problems with singletons
skills: [design-patterns-refactoring]
sources:
  - title: "Refactoring.Guru: creational patterns"
    url: https://refactoring.guru/design-patterns/creational-patterns
  - title: "Wikipedia: Design Patterns (Gang of Four book)"
    url: https://en.wikipedia.org/wiki/Design_Patterns
  - title: "Game Programming Patterns: Singleton"
    url: https://gameprogrammingpatterns.com/singleton.html
---

## Why this matters

**Design patterns** are named, proven solutions to recurring design problems, catalogued in 1994 by the "Gang of Four" (Gamma, Helm, Johnson, Vlissides). Knowing them gives you a vocabulary ("use a strategy here") and ready-made answers, as long as you apply them to real problems rather than for their own sake. **Creational** patterns deal with how objects are created.

## Factory method and simple factory

When code must create one of several implementations based on configuration or input, put that decision in **one place**:

```python
from typing import Protocol, Callable

class Storage(Protocol):
    def save(self, name: str, data: bytes) -> str: ...

class LocalStorage:
    def __init__(self, root): self.root = root
    def save(self, name, data): return f"{self.root}/{name} ({len(data)} bytes)"

class S3Storage:
    def __init__(self, bucket, endpoint): self.bucket, self.endpoint = bucket, endpoint
    def save(self, name, data): return f"s3://{self.bucket}/{name} via {self.endpoint}"

class MemoryStorage:
    def __init__(self): self.files = {}
    def save(self, name, data): self.files[name] = data; return f"memory:{name}"

_REGISTRY: dict[str, Callable[[dict], Storage]] = {
    "local": lambda cfg: LocalStorage(cfg["root"]),
    "s3": lambda cfg: S3Storage(cfg["bucket"], cfg["endpoint"]),
    "memory": lambda cfg: MemoryStorage(),
}

def make_storage(cfg: dict) -> Storage:              # the factory: the only place that knows concrete classes
    try:
        return _REGISTRY[cfg["kind"]](cfg)
    except KeyError:
        raise ValueError(f"unknown storage kind {cfg.get('kind')!r}; choose from {sorted(_REGISTRY)}") from None

for cfg in [{"kind": "local", "root": "/var/app/files"},
            {"kind": "s3", "bucket": "academy-uploads", "endpoint": "storage.yandexcloud.net"},
            {"kind": "memory"}]:
    print(make_storage(cfg).save("report.pdf", b"%PDF-1.7 ..."))
try:
    make_storage({"kind": "ftp"})
except ValueError as e:
    print("error:", e)
```

```text
/var/app/files/report.pdf (12 bytes)
s3://academy-uploads/report.pdf via storage.yandexcloud.net
memory:report.pdf
error: unknown storage kind 'ftp'; choose from ['local', 'memory', 's3']
```

The GoF **factory method** proper lets subclasses decide which class to create (a `Dialog` subclass overrides `create_button()`). An **abstract factory** creates **families** of related objects that must match (a `WindowsWidgets` factory and a `MacWidgets` factory, each creating buttons, checkboxes and menus).

## Builder

When an object has many optional parts or must be assembled step by step, a **builder** avoids constructors with a dozen parameters and lets you validate the result before creating it:

```text
request = (HttpRequestBuilder("https://api.example.com/orders")
           .method("POST").header("Idempotency-Key", key)
           .json(payload).timeout(5).retries(3)
           .build())          # validates: POST with body, timeout > 0, ...
```

In Python and Kotlin, keyword arguments with defaults and dataclasses often replace simple builders; builders remain useful for complex, validated construction (query builders, test data builders).

## Singleton, and why to be careful

A **singleton** ensures one instance with global access. Problems:

- it's **global state**, creating hidden dependencies;
- tests can't easily substitute it or reset it between tests;
- it couples code to a concrete class;
- in concurrent code, lazy initialisation needs care.

Usually better: create **one instance in the composition root** and inject it. "One instance" is a lifetime decision, not a reason for global access.

## Other creational patterns

- **Prototype**: create new objects by copying an existing one (`copy.deepcopy`, game entity templates).
- **Object pool**: reuse expensive objects (database connections, threads, game bullets).
- **Dependency injection containers**: factories for whole object graphs.

## Common mistakes

- **Factories everywhere**, even for objects with one implementation.
- **Singletons for convenience** (`Database.instance()` called from deep in business logic).
- **Builders for simple objects** with two fields.
- **Factory methods that take a type string and grow an if/elif chain** instead of a registry.

## Try it

An app sends notifications by email in production, to the console in development and to a list in tests, chosen by configuration. The code currently has `if settings.ENV == "prod"` checks in several places. Redesign it.

Possible answer: define a `Notifier` interface with `EmailNotifier`, `ConsoleNotifier` and `RecordingNotifier`; a `make_notifier(settings)` factory (registry keyed by setting) used once in the composition root; inject the notifier into services. The environment checks disappear from business code, and tests pass a `RecordingNotifier` directly.

## Summary

- Design patterns are named solutions to recurring problems; use them when the problem actually exists.
- Factories centralise the choice of implementation; abstract factories create matching families; builders assemble complex objects with validation.
- Avoid singletons as global access points; create single instances in the composition root and inject them.

## Key terms

- **Design pattern:** A reusable solution to a recurring design problem.
- **Factory:** An object or function that creates objects, hiding the concrete class.
- **Abstract factory:** A factory for families of related objects.
- **Builder:** Step-by-step construction of a complex object.
- **Singleton:** A class restricted to one globally accessible instance.
- **Prototype:** Creating objects by copying an existing instance.
