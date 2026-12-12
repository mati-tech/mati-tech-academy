---
title: State machines
module: 4
position: 2
minutes: 30
objectives:
  - Describe a device's behaviour as states, events and transitions
  - Draw a state diagram and a transition table
  - Implement a state machine in C with enum and switch
  - Combine state machines with non-blocking timing
skills: [embedded-c-techniques]
sources:
  - title: "Embedded Artistry: State machines"
    url: https://embeddedartistry.com/fieldmanual-terms/state-machine/
  - title: "Arduino: Blink Without Delay"
    url: https://docs.arduino.cc/built-in-examples/digital/BlinkWithoutDelay/
---

## Why this matters

Firmware grows messy fast: flags like `waiting`, `doorOpen`, `alarmArmed` and `buzzerOn` interacting in nested `if`s, until nobody can say what the device does when a button is pressed during a countdown. A **finite state machine (FSM)** describes behaviour as a small set of clear states and the events that move between them. It's the standard way to structure embedded behaviour: traffic lights, vending machines, protocols, washing machines.

## States, events and transitions

- A **state** is a situation the device is in: `IDLE`, `HEATING`, `DONE`.
- An **event** is something that happens: a button press, a timeout, a sensor reading crossing a threshold.
- A **transition** says: in state S, on event E, do action A and go to state T.

A pedestrian crossing:

| State | Event | Action | Next state |
| --- | --- | --- | --- |
| CARS_GREEN | button pressed | (remember request) | CARS_YELLOW |
| CARS_YELLOW | 3 s passed | cars red | WALK |
| WALK | 10 s passed | walk light off, flash | WALK_ENDING |
| WALK_ENDING | 5 s passed | cars green | CARS_GREEN |

Draw it as circles (states) and arrows (transitions labelled with events). If an event isn't listed for a state, it's ignored: a button pressed during WALK does nothing.

## In C: enum and switch

The logic can be written and tested on a PC, with time and inputs passed in:

```c
#include <stdio.h>
#include <stdint.h>
#include <stdbool.h>

typedef enum { CARS_GREEN, CARS_YELLOW, WALK, WALK_ENDING } State;
static const char *NAMES[] = {"CARS_GREEN", "CARS_YELLOW", "WALK", "WALK_ENDING"};

typedef struct {
    State state;
    uint32_t entered_ms;           /* when we entered the current state */
} Crossing;

static void enter(Crossing *c, State s, uint32_t now) {
    c->state = s;
    c->entered_ms = now;
    printf("%6u ms: -> %s\n", (unsigned)now, NAMES[s]);
}

static void update(Crossing *c, bool button, uint32_t now) {
    uint32_t in_state = now - c->entered_ms;
    switch (c->state) {
    case CARS_GREEN:  if (button)            enter(c, CARS_YELLOW, now); break;
    case CARS_YELLOW: if (in_state >= 3000)  enter(c, WALK, now);        break;
    case WALK:        if (in_state >= 10000) enter(c, WALK_ENDING, now); break;
    case WALK_ENDING: if (in_state >= 5000)  enter(c, CARS_GREEN, now);  break;
    }
}

int main(void) {
    Crossing c = {CARS_GREEN, 0};
    printf("%6u ms: start in %s\n", 0u, NAMES[c.state]);
    for (uint32_t t = 0; t <= 25000; t += 100) {       /* simulate 25 s, a pass every 100 ms */
        bool button = (t == 2000) || (t == 6000);      /* second press during WALK is ignored */
        update(&c, button, t);
    }
    return 0;
}
```

Output:

```text
     0 ms: start in CARS_GREEN
  2000 ms: -> CARS_YELLOW
  5000 ms: -> WALK
 15000 ms: -> WALK_ENDING
 20000 ms: -> CARS_GREEN
```

On the board, `update()` is called from `loop()` with `digitalRead()` (debounced) and `millis()`, and the `enter()` function sets the LEDs for each state. Because the state machine never blocks, the device stays responsive.

## Good habits

- **One place sets outputs per state** (in `enter()`, or a function that maps state → outputs). Then the outputs always match the state.
- **Timeouts measured from entering the state**, as above.
- **A `default:` case or a safe state** for impossible values (corrupted memory, future states).
- **Log transitions** over serial during development: the history explains bugs.
- For bigger systems: **hierarchical** state machines or an **event queue** feeding the machine.

## Common mistakes

- **Boolean soup:** several flags that can combine into impossible situations.
- **Blocking inside a state** with `delay()`.
- **Outputs changed in many places**, so they get out of sync with the state.
- **Forgetting events in some states**, discovered only in the field.

## Try it

1. Add a requirement: after the walk phase, the crossing must stay CARS_GREEN for at least 20 seconds before a new press is accepted, but a press during that time should be remembered. Describe the change.
2. Draw the state diagram for a microwave with states IDLE, COOKING, PAUSED and DONE, and events start, door_open, door_close, timer_done and cancel.

Possible answers: 1. Add a `requested` flag set whenever the button is pressed in any state; in CARS_GREEN, move to CARS_YELLOW only when `requested` is set and at least 20 s have passed since entering CARS_GREEN; clear the flag on leaving CARS_GREEN. 2. IDLE --start (door closed)--> COOKING; COOKING --door_open--> PAUSED; PAUSED --door_close then start--> COOKING; COOKING --timer_done--> DONE; DONE --door_open--> IDLE; cancel from COOKING or PAUSED --> IDLE.

## Summary

- An FSM describes behaviour with states, events and transitions.
- A transition table and a diagram make the behaviour reviewable.
- In C: an `enum` for states, a `switch` in an `update()` function, timeouts from state entry.
- Keep it non-blocking, set outputs in one place, and log transitions.

## Key terms

- **Finite state machine (FSM):** A model with a fixed set of states and transitions.
- **State:** A condition the system is in.
- **Event:** Something that can cause a transition.
- **Transition:** A change from one state to another.
- **State diagram:** A drawing of states and transitions.
