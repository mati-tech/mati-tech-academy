---
title: Intelligent agents and environments
module: 1
position: 2
minutes: 35
objectives:
  - Describe agents with PEAS
  - Classify environments
  - Compare agent architectures
skills: [ai-search-reasoning]
sources:
  - title: "Russell and Norvig: AIMA, chapter 2 (intelligent agents)"
    url: https://aima.cs.berkeley.edu/
  - title: "AIMA Python code repository"
    url: https://github.com/aimacode/aima-python
  - title: "Wooldridge: An Introduction to MultiAgent Systems"
    url: https://www.wiley.com/en-us/An+Introduction+to+MultiAgent+Systems%2C+2nd+Edition-p-9780470519462
---

## Why this matters

Before choosing an algorithm, you need to describe the problem precisely: what the system perceives, what it can do, what counts as success, and what the world it acts in is like. The **agent** framework gives a common language for all AI problems, from thermostats to chess programs to delivery robots. It also explains why the same technique works in one setting and fails in another: a strategy that's perfect in a fully observable, predictable world can be useless in a noisy, changing one.

## Agents and PEAS

An **agent** perceives its environment through **sensors** and acts through **actuators**. Its behaviour is a mapping from the history of percepts to actions. To specify a task, describe its **PEAS**:

| | Automated taxi | Spam filter | Chess program |
|---|---|---|---|
| **Performance** | Safe, fast, legal, comfortable, profitable | Spam caught, real mail kept | Win |
| **Environment** | Roads, traffic, pedestrians, weather | Mail stream, users | Board, opponent |
| **Actuators** | Steering, brakes, accelerator, signals | Move to folder, flag | Move pieces |
| **Sensors** | Cameras, lidar, GPS, speedometer | Message content, headers, user actions | Board state |

## Classifying environments

- **Fully vs partially observable**: can the agent see the whole relevant state?
- **Deterministic vs stochastic**: are action outcomes certain?
- **Episodic vs sequential**: do decisions affect future situations?
- **Static vs dynamic**: does the world change while the agent thinks?
- **Discrete vs continuous** states, time and actions.
- **Single vs multi-agent** (cooperative or competitive).
- **Known vs unknown** rules.

Chess is fully observable, deterministic, sequential, static (without a clock), discrete and multi-agent; driving is partially observable, stochastic, sequential, dynamic, continuous and multi-agent, which is why it's so much harder.

## Agent architectures

From simple to sophisticated: **simple reflex** agents (condition–action rules on the current percept), **model-based** agents (keep internal state about the unobserved world), **goal-based** agents (plan actions to reach goals), **utility-based** agents (trade off outcomes by a utility function), and **learning** agents (improve any of these from experience).

The example compares three agents cleaning a row of ten rooms where dirt reappears at random (a stochastic, partially observable environment: each agent only sees its own room). The performance measure is clean rooms per step minus a small cost per move:

```python
import random
def run(agent, steps=2000, n=10, dirt_p=0.03, seed=0):
    rng = random.Random(seed); dirty = [rng.random() < 0.5 for _ in range(n)]; pos = 0; score = 0.0; memory = {}
    for t in range(steps):
        action = agent(pos, dirty[pos], memory, n, t, rng)
        if action == "suck": dirty[pos] = False
        elif action == "left" and pos > 0: pos -= 1; score -= 0.05
        elif action == "right" and pos < n - 1: pos += 1; score -= 0.05
        for i in range(n):
            if rng.random() < dirt_p: dirty[i] = True
        score += sum(not d for d in dirty) / n
    return score / steps
def random_agent(pos, dirt, mem, n, t, rng): return rng.choice(["suck", "left", "right", "stay"])
def reflex_agent(pos, dirt, mem, n, t, rng):
    if dirt: return "suck"
    return rng.choice(["left", "right"])                       # no memory: wanders
def model_based_agent(pos, dirt, mem, n, t, rng):
    if dirt: return "suck"
    mem[pos] = t                                               # remember when each room was last seen clean
    target = min(range(n), key=lambda i: (mem.get(i, -1), abs(i - pos)))   # go to the room not visited for longest
    return "stay" if target == pos else ("left" if target < pos else "right")
for name, agent in [("random", random_agent), ("simple reflex", reflex_agent), ("model-based", model_based_agent)]:
    scores = [run(agent, seed=s) for s in range(5)]
    print(f"{name:14} average performance {sum(scores) / len(scores):.3f}")
```

```text
random         average performance 0.263
simple reflex  average performance 0.506
model-based    average performance 0.735
```

The reflex agent beats random behaviour by always cleaning when it sees dirt, but it wanders aimlessly; the model-based agent keeps a memory of when it last saw each room and patrols the most neglected one, so it finds dirt sooner and scores best. The environment's properties (partial observability, dirt appearing over time) are exactly what make memory valuable.

## Common mistakes

- **Choosing an algorithm before writing down PEAS.**
- **Assuming full observability** when sensors are limited or noisy.
- **Optimising the wrong performance measure** (a taxi that maximises speed, not safety).
- **Ignoring other agents** whose behaviour changes the environment.
- **Treating sequential problems as one-off decisions.**

## Try it

Write the PEAS description and environment classification for a warehouse robot that picks items for orders.

Possible answer: Performance: orders picked correctly per hour, no collisions or damage, energy use; Environment: warehouse aisles, shelves, items, people, other robots; Actuators: wheels, arm, gripper, lights and sounds; Sensors: cameras, lidar, barcode or RFID readers, wheel encoders, force sensors. Partially observable, stochastic (items misplaced, people moving), sequential, dynamic, continuous, multi-agent (cooperative robots, humans), mostly known rules.

## Summary

- Agents perceive with sensors and act with actuators; PEAS specifies a task.
- Environment properties (observability, determinism, dynamics, other agents) determine which techniques fit.
- Architectures range from reflex to model-based, goal-based, utility-based and learning agents; memory helps in partially observable worlds.

## Key terms

- **Agent:** Something that perceives and acts in an environment.
- **PEAS:** Performance, Environment, Actuators, Sensors.
- **Partially observable:** The agent can't sense the whole relevant state.
- **Stochastic:** Outcomes involve randomness.
- **Model-based agent:** An agent that keeps internal state about the world.
