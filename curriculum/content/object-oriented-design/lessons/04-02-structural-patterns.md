---
title: Structural patterns
module: 4
position: 2
minutes: 30
objectives:
  - Use adapter, decorator and facade
  - Compose trees with composite
  - Choose wrappers wisely
skills: [design-patterns-refactoring]
sources:
  - title: "Refactoring.Guru: structural patterns"
    url: https://refactoring.guru/design-patterns/structural-patterns
  - title: "Python docs: functools.wraps"
    url: https://docs.python.org/3/library/functools.html#functools.wraps
---

## Why this matters

**Structural** patterns describe how objects are combined into larger structures: wrapping a third-party API so it fits your interfaces, adding caching or logging without changing a class, simplifying a complicated subsystem, or treating a tree of objects uniformly. You'll use them constantly, often without naming them.

## Adapter

An **adapter** converts one interface into another that clients expect. It's how ports and adapters (lesson 3.3) work: your domain defines `SmsSender.send(phone, text)`, and an adapter translates calls to a provider's API with its own names, parameters and errors.

## Decorator

A **decorator** wraps an object with the **same interface** and adds behaviour before or after delegating: caching, retries, logging, metrics, authorisation. Decorators stack, and each does one thing (SRP), with no changes to the wrapped class (OCP).

```python
import time
from typing import Protocol

class RateSource(Protocol):
    def rate(self, base: str, quote: str) -> float: ...

class SlowBankApi:                                       # the real implementation (pretend network call)
    def __init__(self): self.calls = 0
    def rate(self, base, quote):
        self.calls += 1
        if self.calls == 2: raise ConnectionError("timeout")   # a flaky second call
        return {"USD/RUB": 79.85, "EUR/RUB": 93.10}[f"{base}/{quote}"]

class Retrying:                                          # decorator 1: retries
    def __init__(self, inner: RateSource, attempts=3): self.inner, self.attempts = inner, attempts
    def rate(self, base, quote):
        for i in range(self.attempts):
            try: return self.inner.rate(base, quote)
            except ConnectionError as e:
                print(f"  retry {i + 1} after {e}")
        raise ConnectionError("gave up")

class Caching:                                           # decorator 2: caching with a TTL
    def __init__(self, inner: RateSource, ttl=60, clock=time.monotonic):
        self.inner, self.ttl, self.clock, self.cache = inner, ttl, clock, {}
    def rate(self, base, quote):
        key, now = (base, quote), self.clock()
        if key in self.cache and now - self.cache[key][1] < self.ttl:
            return self.cache[key][0]
        value = self.inner.rate(base, quote)
        self.cache[key] = (value, now)
        return value

api = SlowBankApi()
rates: RateSource = Caching(Retrying(api))               # stack: cache → retry → API
for pair in [("USD", "RUB"), ("USD", "RUB"), ("EUR", "RUB"), ("EUR", "RUB")]:
    print(pair, rates.rate(*pair))
print("real API calls:", api.calls)
```

```text
('USD', 'RUB') 79.85
('USD', 'RUB') 79.85
  retry 1 after timeout
('EUR', 'RUB') 93.1
('EUR', 'RUB') 93.1
real API calls: 3
```

Python's `@decorator` syntax for functions is the same idea applied to functions (use `functools.wraps` to keep names and docstrings). Java I/O streams (`BufferedInputStream(FileInputStream(...))`) are classic decorators.

## Facade

A **facade** offers a simple interface to a complex subsystem: `VideoConverter.convert(file, "mp4")` hiding codecs, containers and bitrate settings, or a `Checkout` facade coordinating cart, pricing, payments and inventory. Clients get simplicity; the subsystem remains available for advanced uses.

## Composite

A **composite** lets clients treat individual objects and groups the same way through a common interface: files and folders (both have `size()`), UI widgets inside containers, product bundles that contain products, organisational units. A folder's `size()` sums its children's sizes recursively.

## Proxy and others

- **Proxy**: same interface, controls access: lazy loading, remote proxies (gRPC stubs), access control, ORM lazy relations.
- **Bridge**: separates an abstraction from its implementation so both vary (shapes × renderers).
- **Flyweight**: shares immutable state among many objects to save memory (glyphs, tiles).

Adapter, decorator and proxy all wrap an object; the difference is **intent**: change the interface (adapter), add behaviour (decorator) or control access (proxy).

## Common mistakes

- **Decorators that change the interface**, so they're no longer substitutable.
- **Deep wrapper stacks** that are hard to debug; keep them few and well named.
- **Facades that become god classes** with all the logic.
- **Adapters leaking provider types** into the domain.

## Try it

You call a third-party geocoding API in several places. It's slow, sometimes fails and charges per request. Design the structure.

Possible answer: define a `Geocoder` port with `locate(address) -> Coordinates | None`; a `ProviderGeocoder` adapter translating the provider's API and errors; then wrap it with `RetryingGeocoder` and `CachingGeocoder` decorators (cache by normalised address), plus a `MeteredGeocoder` decorator counting requests for cost monitoring. Wire the stack in the composition root; tests use a `FakeGeocoder`.

## Summary

- Adapters translate interfaces; decorators add behaviour with the same interface; proxies control access.
- Facades simplify subsystems; composites treat parts and wholes uniformly.
- Wrappers keep classes focused and extensible but should stay few, clear and substitutable.

## Key terms

- **Adapter:** Converts one interface into another.
- **Decorator:** Wraps an object to add behaviour, keeping its interface.
- **Facade:** A simplified interface to a subsystem.
- **Composite:** A tree structure where parts and wholes share an interface.
- **Proxy:** A stand-in controlling access to another object.
