---
title: Finite state machines
module: 4
position: 3
minutes: 30
objectives:
  - Model behaviour as states and transitions
  - Compare Moore and Mealy machines
  - Design an FSM from a specification
skills: [sequential-circuit-design]
sources:
  - title: "All About Circuits: Finite state machines"
    url: https://www.allaboutcircuits.com/textbook/digital/chpt-11/finite-state-machines/
  - title: "Wikipedia: Finite-state machine"
    url: https://en.wikipedia.org/wiki/Finite-state_machine
---

## Why this matters

Traffic lights, vending machines, washing machines, serial protocol decoders and a CPU's control unit all follow a fixed set of **states** and move between them based on inputs. A **finite state machine** (FSM) is the standard way to design such behaviour, in hardware and in firmware alike.

## The parts of an FSM

1. A **state register**: flip-flops holding the current state.
2. **Next-state logic**: combinational logic computing the next state from the current state and inputs.
3. **Output logic**: combinational logic computing outputs.

On each clock edge, the state register loads the next state.

- In a **Moore machine**, outputs depend only on the **state**. Outputs are stable and glitch-free, but react one clock later.
- In a **Mealy machine**, outputs depend on the state **and inputs**. They react immediately and often need fewer states, but can glitch when inputs change.

## Design process

1. Describe the behaviour in words and list the inputs and outputs.
2. Draw a **state diagram**: circles for states, arrows for transitions labelled with input conditions.
3. Write a **state transition table**.
4. **Encode** states in bits (binary, Gray or one-hot).
5. Derive the next-state and output logic (K-maps), or describe it in an HDL and let tools do it.

## Example: a sequence detector

Detect the bit sequence `101` on a serial input, allowing overlaps (`10101` contains two). A Moore design needs four states:

| State | Meaning | Input 0 → | Input 1 → | Output |
|---|---|---|---|---|
| S0 | Nothing matched | S0 | S1 | 0 |
| S1 | Seen `1` | S2 | S1 | 0 |
| S2 | Seen `10` | S0 | S3 | 0 |
| S3 | Seen `101` | S2 | S1 | 1 |

From S3, a 0 means the last two bits are `10`, so go to S2 (the overlap). A 1 means only `1` is useful, so go to S1.

```python
NEXT = {("S0", 0): "S0", ("S0", 1): "S1", ("S1", 0): "S2", ("S1", 1): "S1",
        ("S2", 0): "S0", ("S2", 1): "S3", ("S3", 0): "S2", ("S3", 1): "S1"}
OUTPUT = {"S0": 0, "S1": 0, "S2": 0, "S3": 1}            # Moore: output from state only

def run(bits, state="S0"):
    trace = []
    for b in bits:
        state = NEXT[(state, b)]                          # one clock edge
        trace.append(OUTPUT[state])
    return trace

stream = [1, 0, 1, 0, 1, 1, 0, 0, 1, 0, 1]
out = run(stream)
print("input :", "".join(map(str, stream)))
print("output:", "".join(map(str, out)))
print("detections at positions:", [i for i, o in enumerate(out) if o])

ENCODE = {"S0": "00", "S1": "01", "S2": "10", "S3": "11"}   # binary encoding: 2 flip-flops
print("binary encoding uses", len(next(iter(ENCODE.values()))), "flip-flops; one-hot would use", len(ENCODE))
```

```text
input : 10101100101
output: 00101000001
detections at positions: [2, 4, 10]
binary encoding uses 2 flip-flops; one-hot would use 4
```

The output goes high once the state register enters S3, at the clock edge that samples the final `1` of each `101`: positions 2, 4 and 10, including the overlapping match at 4.

## State encoding

- **Binary**: ⌈log₂ N⌉ flip-flops; fewest flip-flops, more next-state logic.
- **One-hot**: one flip-flop per state; very simple logic, common in FPGAs, which have many flip-flops.
- **Gray**: adjacent states differ in one bit; reduces glitches and power for sequential paths.

Always define what happens in **unused states** (a 3-state machine in 2 flip-flops has one) so the machine recovers if noise puts it there.

## Common mistakes

- **Missing transitions**: every state needs an arrow for every input combination.
- **Ignoring overlaps** in sequence detectors.
- **Unreachable or unrecoverable states** after reset or noise.
- **Mealy outputs used without registering** them, passing glitches on.
- **No reset state.**

## Try it

Design the states for a parking barrier: it opens when a valid ticket is inserted, stays open while a car is detected, and closes 5 seconds after the car has passed. List the states and inputs.

Possible answer: states CLOSED, OPEN_WAITING_CAR, CAR_PRESENT, CLOSING_TIMER. Inputs: valid_ticket, car_sensor, timer_done. CLOSED → OPEN_WAITING_CAR on valid_ticket; → CAR_PRESENT when car_sensor = 1; → CLOSING_TIMER when car_sensor = 0 (start timer); back to CAR_PRESENT if car_sensor = 1 again; → CLOSED on timer_done. Output barrier_up is 1 in every state except CLOSED.

## Summary

- An FSM is a state register plus next-state and output logic, updated on each clock edge.
- Moore outputs depend on state (stable); Mealy outputs also on inputs (faster).
- Design with diagrams and tables, choose an encoding, and handle overlaps, unused states and reset.

## Key terms

- **Finite state machine:** A system with a finite set of states and rules for moving between them.
- **State diagram:** A drawing of states and transitions.
- **Moore machine:** Outputs depend only on the current state.
- **Mealy machine:** Outputs depend on the state and current inputs.
- **One-hot encoding:** One flip-flop per state, exactly one set.
