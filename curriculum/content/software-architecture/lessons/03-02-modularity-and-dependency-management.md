---
title: Modularity and dependency management
module: 3
position: 2
minutes: 30
objectives:
  - Measure coupling and cohesion
  - Apply dependency rules between modules
  - Detect cycles
skills: [architecture-quality-tradeoffs]
sources:
  - title: "Robert C. Martin: package coupling metrics (instability and abstractness)"
    url: https://en.wikipedia.org/wiki/Software_package_metrics
  - title: "import-linter (Python)"
    url: https://import-linter.readthedocs.io/
  - title: "ArchUnit (Java)"
    url: https://www.archunit.org/
---

## Why this matters

Boundaries drawn on a whiteboard decay unless they're visible and enforced in code. Over time, "just one import" from billing into enrolment's internals turns a modular design into a ball of mud. Measuring dependencies, and failing the build when rules break, keeps the architecture you designed.

## Coupling and cohesion between modules

- **Afferent coupling (Ca)**: how many other modules depend on this one (incoming).
- **Efferent coupling (Ce)**: how many modules this one depends on (outgoing).
- **Instability** I = Ce / (Ca + Ce): 0 means stable (many depend on it, it depends on little), 1 means unstable (easy to change, nothing depends on it).
- **Stable dependencies principle**: depend in the direction of stability. Foundational modules should be stable and abstract; volatile feature modules should be unstable.
- **Cycles** between modules are the most damaging: they can't be built, tested, released or understood separately (**acyclic dependencies principle**).

```python
deps = {    # module -> modules it imports (extracted from code by a tool in practice)
    "web":           {"enrolment", "catalogue", "billing", "identity"},
    "enrolment":     {"catalogue", "identity", "shared_kernel", "billing"},
    "billing":       {"identity", "shared_kernel", "enrolment"},      # suspicious
    "catalogue":     {"shared_kernel"},
    "identity":      {"shared_kernel"},
    "shared_kernel": set(),
}

def metrics(deps):
    ca = {m: sum(m in d for d in deps.values()) for m in deps}
    for m in deps:
        ce = len(deps[m])
        inst = ce / (ca[m] + ce) if ca[m] + ce else 0
        yield m, ca[m], ce, inst

print(f"{'module':14} {'Ca':>3} {'Ce':>3} {'I':>5}")
for m, ca, ce, i in sorted(metrics(deps), key=lambda r: r[3]):
    print(f"{m:14} {ca:>3} {ce:>3} {i:>5.2f}")

def cycles(deps):
    found, path, state = [], [], {}
    def visit(m):
        state[m] = "active"; path.append(m)
        for n in sorted(deps.get(m, ())):
            if state.get(n) == "active": found.append(path[path.index(n):] + [n])
            elif n not in state: visit(n)
        path.pop(); state[m] = "done"
    for m in sorted(deps):
        if m not in state: visit(m)
    return found

print("cycles:", [" -> ".join(c) for c in cycles(deps)])
```

```text
module          Ca  Ce     I
shared_kernel    4   0  0.00
identity         3   1  0.25
catalogue        2   1  0.33
billing          2   3  0.60
enrolment        2   4  0.67
web              0   4  1.00
cycles: ['billing -> enrolment -> billing']
```

The cycle between billing and enrolment means neither can change or be extracted without the other. Typical fixes: move the shared concept into its own module, invert the dependency through an interface owned by the stable side, or replace the call with an event (billing publishes `PaymentSucceeded`; enrolment reacts).

## Enforcing rules

Write the intended rules down and check them automatically in CI:

```text
# import-linter configuration (setup.cfg / .importlinter)
[importlinter:contract:layers]
name = Feature modules depend only downwards
type = layers
layers =
    academy.web
    academy.enrolment | academy.billing | academy.catalogue
    academy.identity
    academy.shared_kernel

[importlinter:contract:core-independent]
name = Domain code does not import frameworks
type = forbidden
source_modules = academy.enrolment.domain
forbidden_modules = django, sqlalchemy, requests
```

Equivalent tools: **ArchUnit** (Java/Kotlin), **NetArchTest** (.NET), **dependency-cruiser** (JavaScript/TypeScript), **go-arch-lint**, Nx module boundaries, and build-system visibility rules (Bazel, Gradle modules, Java modules). Such checks are **fitness functions** (lesson 5.3).

## Practical guidelines

- Make modules expose a small **public API** (an `api` package or `__init__` exports); treat everything else as private.
- **No cross-module database access**: go through the owning module's API or events.
- Watch **"shared" or "common" modules** that grow into dumping grounds; keep them small and stable.
- Visualise dependencies periodically (pydeps, Structure101, IDE diagrams) and discuss surprises.

## Common mistakes

- **Rules only in documentation**, never enforced.
- **Cycles tolerated** because "it works".
- **Huge `utils`/`common` modules** that everything depends on and that change constantly.
- **Reaching into other modules' internals** or tables.
- **Optimising metrics** instead of understanding why dependencies exist.

## Try it

Your metrics show `shared_kernel` with I = 0.0 changing in every sprint, and `reporting` with I = 0.9 that nothing depends on. Is that a problem?

Possible answer: `reporting` being unstable is fine: it depends on others and nothing depends on it, so it's cheap to change. `shared_kernel` is the problem: everything depends on it (stable by position) yet it changes constantly, so each change ripples to every module. Split it: keep only truly stable shared concepts (IDs, money, time), move volatile parts into the modules that own them, and introduce abstractions where modules need to vary.

## Summary

- Measure module dependencies: afferent and efferent coupling, instability, and especially cycles.
- Depend towards stability, break cycles with extraction, inversion or events, and keep shared modules small.
- Enforce dependency rules in CI with tools like import-linter or ArchUnit.

## Key terms

- **Afferent / efferent coupling:** Incoming / outgoing dependencies of a module.
- **Instability:** Ce / (Ca + Ce), how easily a module can change without affecting others.
- **Acyclic dependencies principle:** Module dependency graphs should have no cycles.
- **Stable dependencies principle:** Depend in the direction of stability.
- **Public API (module):** The part of a module others may use.
