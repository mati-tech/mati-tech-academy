---
title: Latches and flip-flops
module: 4
position: 1
minutes: 30
objectives:
  - Explain how feedback stores a bit
  - Describe SR latches and D, JK and T flip-flops
  - Read timing diagrams
skills: [sequential-circuit-design]
sources:
  - title: "All About Circuits: Multivibrators, latches and flip-flops"
    url: https://www.allaboutcircuits.com/textbook/digital/chpt-10/digital-logic-with-feedback/
  - title: "Wikipedia: Flip-flop (electronics)"
    url: https://en.wikipedia.org/wiki/Flip-flop_(electronics)
---

## Why this matters

So far, outputs depended only on current inputs. Real systems need **memory**: a counter remembers its count, a CPU its registers, a traffic light its current state. Memory in logic comes from **feedback**, and the **D flip-flop** is the basic storage cell of almost every digital design.

## Feedback: the SR latch

Two cross-coupled NOR gates form an **SR latch**. S (set) makes Q = 1, R (reset) makes Q = 0, and when both are 0 the latch **holds** its value, because each gate's output keeps the other in place. S = R = 1 is **forbidden**: both outputs go low, and releasing both at once leaves an unpredictable result.

```python
def nor(a, b): return 1 - (a | b)

def sr_latch(s, r, q, steps=4):               # iterate the feedback loop until it settles
    qn = 1 - q
    for _ in range(steps):
        q, qn = nor(r, qn), nor(s, q)
    return q

q = 0
for s, r, note in [(1, 0, "set"), (0, 0, "hold"), (0, 1, "reset"), (0, 0, "hold"), (1, 0, "set")]:
    q = sr_latch(s, r, q)
    print(f"S={s} R={r} -> Q={q}  ({note})")
```

```text
S=1 R=0 -> Q=1  (set)
S=0 R=0 -> Q=1  (hold)
S=0 R=1 -> Q=0  (reset)
S=0 R=0 -> Q=0  (hold)
S=1 R=0 -> Q=1  (set)
```

## Gated D latch and edge-triggered D flip-flop

- A **gated D latch** copies D to Q while an enable input is high and holds when it's low. It's **level-sensitive**, so Q can change many times while enable is high.
- A **D flip-flop** copies D to Q only at the **rising edge** of the clock, the instant it goes from 0 to 1. Between edges, Q holds regardless of D. It's built from two latches in a master–slave arrangement.

Edge triggering is what makes **synchronous design** work: every flip-flop updates at the same instant, and the logic between them has a whole clock period to settle.

## Reading a timing diagram

A timing diagram shows signals over time. For a D flip-flop, find each rising clock edge and look at D just before it; Q takes that value and keeps it until the next edge. For example:

| Time | Event | D | Q |
|---|---|---|---|
| t0 | start | 0 | 0 |
| t1 | D rises between edges | 1 | 0 (no edge yet) |
| t2 | rising edge 1 | 1 | 1 |
| t3 | D falls, then rises again before the next edge | 1 | 1 (the short pulse is ignored) |
| t4 | rising edge 2 | 1 | 1 |
| t5 | D falls | 0 | 1 |
| t6 | rising edge 3 | 0 | 0 |

Changes in D between edges don't affect Q. A gated D latch with the clock as its enable would have followed the short pulse at t3 if it happened while the clock was high.

## Other flip-flops

| Type | Inputs | Behaviour at the clock edge |
|---|---|---|
| D | D | Q ← D |
| T | T | T = 1 toggles Q; T = 0 holds |
| JK | J, K | 00 hold, 10 set, 01 reset, 11 toggle |

Flip-flops often also have asynchronous **reset** and **set** (preset) inputs that act immediately, without waiting for the clock, so a system starts in a known state. The 74HC74 contains two D flip-flops with preset and clear.

## Common mistakes

- **Using latches where flip-flops are needed**: level sensitivity causes values to race through.
- **Applying S = R = 1** to an SR latch.
- **Reading timing diagrams on the wrong edge.**
- **No reset**, so the circuit starts in a random state.
- **Gating the clock with logic**, which causes glitches and skew. Use an enable input instead.

## Try it

A T flip-flop starts at Q = 0 with T = 1. What is Q after each of four rising edges? What does this circuit do to the clock frequency?

Possible answer: 1, 0, 1, 0. Q toggles at every edge, so its frequency is half the clock: a divide-by-2 circuit.

## Summary

- Feedback stores bits: the SR latch holds its value when S = R = 0.
- Latches are level-sensitive; D flip-flops sample D only at the clock edge, enabling synchronous design.
- T and JK flip-flops toggle; asynchronous reset gives a known starting state.

## Key terms

- **Latch:** A level-sensitive storage element.
- **Flip-flop:** An edge-triggered storage element.
- **Clock edge:** The transition of the clock (usually 0 to 1) when flip-flops update.
- **Synchronous design:** All state changes happen on a common clock edge.
- **Asynchronous reset:** A reset that acts immediately, independent of the clock.
