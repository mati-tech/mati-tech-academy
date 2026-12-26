---
title: Bayesian networks
module: 3
position: 3
minutes: 45
objectives:
  - Build a Bayesian network
  - Compute queries by inference
  - Explain conditional independence
skills: [ai-search-reasoning]
sources:
  - title: "Pearl: Probabilistic Reasoning in Intelligent Systems (1988)"
    url: https://doi.org/10.1016/C2009-0-27609-4
  - title: "Russell and Norvig: AIMA, chapter 13 (probabilistic reasoning)"
    url: https://aima.cs.berkeley.edu/
  - title: "pgmpy documentation (probabilistic graphical models in Python)"
    url: https://pgmpy.org/
---

## Why this matters

A full joint probability table over 30 yes/no variables needs over a billion numbers: impossible to specify or learn. Yet real domains have structure: a disease causes symptoms, a fault causes alarms, and most variables directly depend on only a few others. **Bayesian networks**, developed by Judea Pearl and others in the 1980s, exploit that structure: a directed graph of causes and effects plus small local probability tables. They power diagnosis systems, troubleshooting assistants, risk models and spam filters, and they make reasoning transparent: you can see why the model believes what it believes.

## The structure

- **Nodes** are random variables; **arrows** point from direct causes to effects.
- Each node has a **conditional probability table (CPT)** giving its distribution for each combination of its parents' values.
- The joint distribution factorises: P(x1, ..., xn) = Π P(xi | parents(xi)).
- A node is **conditionally independent** of its non-descendants given its parents; more generally, **d-separation** in the graph tells which variables are independent given which evidence.

## The burglary alarm

Pearl's classic example: a burglary or an earthquake can set off a home alarm; two neighbours, John and Mary, may call when they hear it (John sometimes confuses the phone with the alarm; Mary often misses it with music on). The example builds the network with the textbook's probabilities, computes P(Burglary | both call) exactly by enumeration, estimates it by **likelihood weighting** (sampling), and shows "explaining away":

```python
import itertools, random
P_B, P_E = 0.001, 0.002
P_A = {(True, True): 0.95, (True, False): 0.94, (False, True): 0.29, (False, False): 0.001}
P_J = {True: 0.90, False: 0.05}; P_M = {True: 0.70, False: 0.01}
def p(val, prob): return prob if val else 1 - prob
def joint(b, e, a, j, m): return p(b, P_B) * p(e, P_E) * p(a, P_A[(b, e)]) * p(j, P_J[a]) * p(m, P_M[a])
def query(target, evidence):
    totals = {True: 0.0, False: 0.0}
    for b, e, a, j, m in itertools.product([True, False], repeat=5):
        world = dict(B=b, E=e, A=a, J=j, M=m)
        if all(world[k] == v for k, v in evidence.items()): totals[world[target]] += joint(b, e, a, j, m)
    return totals[True] / (totals[True] + totals[False])
print(f"P(burglary)                          = {P_B:.4f}  (prior)")
print(f"P(burglary | John calls)             = {query('B', {'J': True}):.4f}")
print(f"P(burglary | John and Mary call)     = {query('B', {'J': True, 'M': True}):.4f}")
print(f"P(burglary | alarm)                  = {query('B', {'A': True}):.4f}")
print(f"P(burglary | alarm, earthquake)      = {query('B', {'A': True, 'E': True}):.4f}  (the earthquake explains the alarm away)")
rng = random.Random(1); wsum = {True: 0.0, False: 0.0}
for _ in range(200_000):                                   # likelihood weighting with evidence J = M = True
    b = rng.random() < P_B; e = rng.random() < P_E; a = rng.random() < P_A[(b, e)]
    wsum[b] += P_J[a] * P_M[a]
print(f"likelihood weighting estimate (200,000 samples) of P(burglary | John and Mary call) = {wsum[True] / (wsum[True] + wsum[False]):.4f}")
print(f"numbers needed: network {1 + 1 + 4 + 2 + 2}, full joint table {2 ** 5 - 1}")
```

```text
P(burglary)                          = 0.0010  (prior)
P(burglary | John calls)             = 0.0163
P(burglary | John and Mary call)     = 0.2842
P(burglary | alarm)                  = 0.3736
P(burglary | alarm, earthquake)      = 0.0033  (the earthquake explains the alarm away)
likelihood weighting estimate (200,000 samples) of P(burglary | John and Mary call) = 0.2702
numbers needed: network 10, full joint table 31
```

Even when both neighbours call, a burglary is only about 28% likely, because burglaries are so rare and false alarms happen; John calling alone raises it only to about 1.6%. Knowing that an earthquake happened sharply lowers the probability of burglary given the alarm: the earthquake **explains away** the alarm, a pattern of reasoning that's natural in Bayesian networks and hard to get right with rules. Sampling approximates the exact answer, which is how large networks are queried when exact inference is too expensive. With five variables the saving is small (10 numbers instead of 31), but it grows exponentially with network size.

## Building networks in practice

- Structure from experts (causal knowledge) or learned from data (structure learning, with caution).
- CPTs estimated from data, literature or expert judgement; check with sensitivity analysis.
- Libraries: pgmpy (Python), commercial tools for diagnosis and risk (Netica, Hugin, GeNIe).
- **Dynamic Bayesian networks** and **hidden Markov models** handle time (speech, tracking); Kalman filters are a continuous special case.

## Common mistakes

- **Arrows that don't reflect causes**, making CPTs hard to estimate and the graph dense.
- **Too many parents** per node (CPTs grow exponentially).
- **Treating correlation in data as causal structure.**
- **Ignoring explaining away** when reasoning informally.
- **Unvalidated probabilities** from guesswork.

## Try it

Sketch a Bayesian network for a car that won't start, with variables Battery flat, Fuel empty, Starter broken, Lights work, Engine cranks, Car starts. Which evidence would you check first and why?

Possible answer: Battery flat → Lights work, Battery flat → Engine cranks, Starter broken → Engine cranks, Engine cranks → Car starts, Fuel empty → Car starts. Checking whether the lights work first is cheap and very informative: lights off strongly indicates a flat battery (and explains away a broken starter); lights on with no cranking points to the starter; cranking without starting points to fuel. A troubleshooting system chooses the next test by expected information gain per cost.

## Summary

- Bayesian networks represent joint distributions compactly with a causal graph and local CPTs.
- Inference computes posteriors exactly (enumeration, variable elimination) or approximately (sampling).
- They capture patterns such as base rates and explaining away, and extend to time with dynamic networks.

## Key terms

- **Bayesian network:** A directed acyclic graph with conditional probability tables.
- **CPT:** Conditional probability table for a node given its parents.
- **Conditional independence:** Independence of variables given other variables.
- **Explaining away:** One cause becoming less likely when another explains the evidence.
- **Likelihood weighting:** Sampling that weights samples by the probability of the evidence.
