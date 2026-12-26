---
title: Reinforcement learning
module: 4
position: 3
minutes: 45
objectives:
  - Model problems as MDPs
  - Compute policies with value iteration
  - Learn with Q-learning
skills: [ai-learning-methods]
sources:
  - title: "Sutton and Barto: Reinforcement Learning, An Introduction (2nd edition, free online)"
    url: https://incompleteideas.net/book/the-book-2nd.html
  - title: "Watkins and Dayan: Q-learning (Machine Learning, 1992)"
    url: https://doi.org/10.1007/BF00992698
  - title: "Gymnasium documentation (reinforcement learning environments)"
    url: https://gymnasium.farama.org/
---

## Why this matters

Some problems have no labelled answers, only consequences: a robot learning to walk, a system controlling a data centre's cooling, a program learning to play games, a recommender deciding what to show next. **Reinforcement learning (RL)** learns behaviour from rewards by interacting with an environment. It produced AlphaGo and game-playing agents, and it's used in robotics, control and (as reinforcement learning from human feedback) to fine-tune large language models. RL is powerful but data-hungry and tricky: an agent will exploit any loophole in its reward.

## Markov decision processes

An **MDP** has **states** S, **actions** A, **transition probabilities** P(s' | s, a), **rewards** R(s, a, s') and a **discount factor** γ (0 to 1) that values near rewards more than far ones. A **policy** π chooses an action in each state; the goal is the policy maximising expected discounted return. The **value** V(s) is the expected return from s under the optimal policy, satisfying the **Bellman equation**: V(s) = max over a of Σ P(s' | s, a) [R + γ V(s')].

- **Planning** (the model is known): **value iteration** applies the Bellman update until values converge.
- **Learning** (the model is unknown): **Q-learning** learns action values Q(s, a) from experience: Q ← Q + α [r + γ max Q(s', ·) − Q].
- **Exploration vs exploitation**: try new actions (ε-greedy) to discover better ones while using what works.

## A gridworld

The example uses a 4 × 5 grid with a goal (+10), a pit (−10), a wall, a small cost per step, and slippery moves (80% go as intended, 20% slip sideways). It computes the optimal policy by value iteration, then lets a Q-learning agent learn by trial and error without knowing the transition rules:

```python
import random
rows, cols = 4, 5
goal, pit, wall = (0, 4), (1, 4), (1, 1)
acts = {"^": (-1, 0), "v": (1, 0), "<": (0, -1), ">": (0, 1)}
side = {"^": "<>", "v": "<>", "<": "^v", ">": "^v"}
states = [(r, c) for r in range(rows) for c in range(cols) if (r, c) != wall]
def move(s, a):
    r, c = s[0] + acts[a][0], s[1] + acts[a][1]
    return (r, c) if 0 <= r < rows and 0 <= c < cols and (r, c) != wall else s
def outcomes(s, a):                                    # (probability, next state)
    return [(0.8, move(s, a))] + [(0.1, move(s, b)) for b in side[a]]
def reward(s2): return 10 if s2 == goal else -10 if s2 == pit else -0.4
gamma = 0.95
V = {s: 0.0 for s in states}
for it in range(200):
    newV = {s: 0.0 if s in (goal, pit) else max(sum(p * (reward(s2) + gamma * V[s2]) for p, s2 in outcomes(s, a)) for a in acts) for s in states}
    delta = max(abs(newV[s] - V[s]) for s in states); V = newV
    if delta < 1e-6: break
policy = {s: max(acts, key=lambda a: sum(p * (reward(s2) + gamma * V[s2]) for p, s2 in outcomes(s, a))) for s in states if s not in (goal, pit)}
def show(pol):
    for r in range(rows):
        print("  " + " ".join("G" if (r, c) == goal else "P" if (r, c) == pit else "#" if (r, c) == wall else pol[(r, c)] for c in range(cols)))
print(f"value iteration converged after {it + 1} sweeps; optimal policy:"); show(policy)
rng = random.Random(0); Q = {(s, a): 0.0 for s in states for a in acts}
def step(s, a):
    x = rng.random(); s2 = move(s, a) if x < 0.8 else move(s, side[a][0] if x < 0.9 else side[a][1]); return s2, reward(s2)
for episode in range(5000):
    s = (3, 0); eps = max(0.05, 1 - episode / 2000)
    for _ in range(100):
        a = rng.choice(list(acts)) if rng.random() < eps else max(acts, key=lambda a: Q[(s, a)])
        s2, r = step(s, a)
        target = r if s2 in (goal, pit) else r + gamma * max(Q[(s2, b)] for b in acts)
        Q[(s, a)] += 0.1 * (target - Q[(s, a)]); s = s2
        if s in (goal, pit): break
learned = {s: max(acts, key=lambda a: Q[(s, a)]) for s in states if s not in (goal, pit)}
print("Q-learning policy after 5,000 episodes:"); show(learned)
agree = sum(learned[s] == policy[s] for s in policy)
print(f"agrees with the optimal policy in {agree} of {len(policy)} states; V(start) = {V[(3, 0)]:.2f}, learned max Q(start) = {max(Q[((3, 0), a)] for a in acts):.2f}")
```

```text
value iteration converged after 36 sweeps; optimal policy:
  > > > > G
  ^ # ^ ^ P
  ^ > ^ ^ v
  ^ > ^ ^ <
Q-learning policy after 5,000 episodes:
  > > > > G
  ^ # ^ < P
  ^ > ^ < v
  ^ > ^ < <
agrees with the optimal policy in 14 of 17 states; V(start) = 3.83, learned max Q(start) = 4.06
```

Value iteration finds the optimal policy using the known rules: head for the goal along a route that keeps a safe distance from the pit where possible, since slipping sideways next to it is costly. Q-learning, which never sees the rules, learns a policy that matches it in most states and estimates nearly the same value for the start; differences remain in rarely visited states, typical of learning from limited experience.

## RL in the real world

- **Deep RL** replaces tables with neural networks (DQN for Atari games, policy-gradient methods such as PPO).
- **Simulation first**: real robots and plants can't afford millions of trials; train in simulators and transfer carefully.
- **Reward design** is hard: agents exploit loopholes ("reward hacking").
- **Offline RL** learns from logged data; **bandits** handle single-step choices (A/B testing, recommendations).
- **RLHF** fine-tunes language models using rewards learned from human preferences.

## Common mistakes

- **Rewarding the wrong thing**, producing unintended behaviour.
- **No exploration**, getting stuck with a poor policy.
- **Using RL where supervised learning or planning would do.**
- **Trusting simulation results** without testing transfer to reality.
- **Unstable training** from poorly tuned learning rates and discounting.

## Try it

A cleaning robot is rewarded +1 for each piece of dirt it collects. After training it learns to dump dirt and collect it again. What went wrong, and how would you fix the reward?

Possible answer: the reward measured an activity (collecting) rather than the goal (a clean floor), so the agent found a loophole that maximises reward without achieving the goal: reward hacking. Reward the outcome instead (the amount of clean floor, or a penalty for dirt present each step), penalise dumping, and test the trained policy for unexpected behaviour; in general, design rewards around the true objective and review agents' behaviour, not just their scores.

## Summary

- RL learns behaviour from rewards; MDPs formalise states, actions, transitions, rewards and discounting.
- Value iteration plans with a known model; Q-learning learns action values from experience with exploration.
- Real RL needs careful reward design, simulation, and checks for reward hacking; it underlies game agents, control and RLHF.

## Key terms

- **MDP:** Markov decision process.
- **Policy:** A rule for choosing actions in each state.
- **Bellman equation:** The recursive relation defining optimal values.
- **Q-learning:** Learning action values from experienced transitions.
- **Reward hacking:** An agent maximising reward in unintended ways.
