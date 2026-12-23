---
title: Behavioural patterns
module: 4
position: 3
minutes: 30
objectives:
  - Use strategy, observer and command
  - Model states with the state pattern
  - Avoid pattern overuse
skills: [design-patterns-refactoring]
sources:
  - title: "Refactoring.Guru: behavioural patterns"
    url: https://refactoring.guru/design-patterns/behavioral-patterns
  - title: "Game Programming Patterns: Command"
    url: https://gameprogrammingpatterns.com/command.html
  - title: "Game Programming Patterns: Observer"
    url: https://gameprogrammingpatterns.com/observer.html
---

## Why this matters

**Behavioural** patterns describe how objects share responsibilities and communicate: swapping algorithms, reacting to events without tight coupling, turning actions into objects that can be queued or undone, and organising state-dependent behaviour. They're everywhere in frameworks: event listeners, middleware, undo stacks, workflow engines.

## Strategy

A **strategy** encapsulates an interchangeable algorithm behind an interface: pricing rules, routing algorithms, compression methods, sorting keys. The discount rules in lesson 3.1 were strategies. In languages with first-class functions, a strategy is often just a function parameter (`sorted(items, key=...)`).

## Observer

An **observer** (publish–subscribe) lets objects subscribe to events from a subject without the subject knowing who they are. GUIs, Godot signals, domain events ("OrderPaid") and message brokers all use it. Watch out for memory leaks (unsubscribe), unexpected ordering and cascades of updates.

## Command

A **command** turns a request into an object with everything needed to execute it, so it can be **queued, logged, retried, sent over a network or undone**.

```python
from dataclasses import dataclass, field
from typing import Protocol, Callable

@dataclass
class Document:
    text: str = ""

class Command(Protocol):
    def do(self, doc: Document) -> None: ...
    def undo(self, doc: Document) -> None: ...

@dataclass
class Insert:
    pos: int; s: str
    def do(self, doc): doc.text = doc.text[:self.pos] + self.s + doc.text[self.pos:]
    def undo(self, doc): doc.text = doc.text[:self.pos] + doc.text[self.pos + len(self.s):]

@dataclass
class Delete:
    pos: int; n: int
    removed: str = ""
    def do(self, doc):
        self.removed = doc.text[self.pos:self.pos + self.n]
        doc.text = doc.text[:self.pos] + doc.text[self.pos + self.n:]
    def undo(self, doc): doc.text = doc.text[:self.pos] + self.removed + doc.text[self.pos:]

@dataclass
class Editor:
    doc: Document = field(default_factory=Document)
    done: list = field(default_factory=list)
    undone: list = field(default_factory=list)
    listeners: list[Callable[[str], None]] = field(default_factory=list)   # observer
    def run(self, cmd: Command):
        cmd.do(self.doc); self.done.append(cmd); self.undone.clear(); self._notify()
    def undo(self):
        if self.done:
            cmd = self.done.pop(); cmd.undo(self.doc); self.undone.append(cmd); self._notify()
    def redo(self):
        if self.undone:
            cmd = self.undone.pop(); cmd.do(self.doc); self.done.append(cmd); self._notify()
    def _notify(self):
        for listener in self.listeners: listener(self.doc.text)

ed = Editor()
ed.listeners.append(lambda text: print(f"  view: {text!r}"))
ed.run(Insert(0, "Hello world"))
ed.run(Insert(5, ","))
ed.run(Delete(7, 5))
ed.run(Insert(7, "Kazan"))
print("undo twice:"); ed.undo(); ed.undo()
print("redo:"); ed.redo()
print("history:", [type(c).__name__ for c in ed.done])
```

```text
  view: 'Hello world'
  view: 'Hello, world'
  view: 'Hello, '
  view: 'Hello, Kazan'
undo twice:
  view: 'Hello, '
  view: 'Hello, world'
redo:
  view: 'Hello, '
history: ['Insert', 'Insert', 'Delete']
```

## State

The **state** pattern gives each state of an object its own class with the behaviour for that state; the object delegates to its current state, and states decide transitions. An order (`Draft → Paid → Shipped → Delivered`, or `Cancelled`) where `cancel()` means different things in each state is a good fit. For simpler cases, an enum and `match` (as in game AI, lesson 4.2 of the game course) is enough.

## Others worth knowing

- **Template method**: a base class defines an algorithm's skeleton; subclasses fill in steps (consider strategy instead to avoid inheritance).
- **Iterator**: traverse a collection without exposing its structure (Python generators).
- **Chain of responsibility**: pass a request along handlers until one handles it (middleware pipelines, event bubbling).
- **Mediator**: centralise complex communication between objects (a dialog coordinating its widgets).
- **Visitor**: add operations to a fixed set of types (lesson 2.2).

## Avoid pattern overuse

Patterns are tools for problems, not goals. Signs of overuse: a `StrategyFactoryProvider` for one algorithm, observers making control flow impossible to follow, or patterns added "for flexibility" nobody needs. Start simple; refactor to a pattern when the problem appears (*Refactoring to Patterns*, Joshua Kerievsky).

## Common mistakes

- **Observers without unsubscribing** (leaks, events to dead objects).
- **Commands that can't be undone correctly** because they don't save the needed state (like `Delete.removed`).
- **State logic split** between state classes and the context.
- **Pattern names in class names** without the pattern's intent.

## Try it

A video encoding service must support several codecs, notify the UI of progress, let users cancel or retry jobs, and track job status (queued, running, done, failed). Which patterns fit where?

Possible answer: strategy for codecs (`H264Encoder`, `AV1Encoder` behind `Encoder`); observer for progress events to the UI and metrics; command objects for jobs (`EncodeJob` with parameters, queued, retried and logged); state (or an enum state machine) for job status with valid transitions and cancel behaviour per state.

## Summary

- Strategy swaps algorithms; observer decouples event producers from consumers; command turns actions into objects for queues, retries and undo.
- The state pattern organises behaviour that depends on an object's state.
- Apply patterns when the problem is real, and refactor towards them as needs appear.

## Key terms

- **Strategy:** An interchangeable algorithm behind an interface.
- **Observer:** Subscribers notified of a subject's events.
- **Command:** A request encapsulated as an object.
- **State pattern:** State-specific behaviour in separate state objects.
- **Chain of responsibility:** Passing a request along a chain of handlers.
