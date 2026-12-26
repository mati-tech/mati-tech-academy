---
title: "Case study: planning deliveries with AI"
module: 6
position: 1
minutes: 45
objectives:
  - Combine search, constraints and learning
  - Compare techniques on a real problem
  - Measure the results
skills: [ai-search-reasoning, ai-learning-methods, ai-evaluation-responsible-use]
sources:
  - title: "Google OR-Tools: Vehicle routing"
    url: https://developers.google.com/optimization/routing
  - title: "Croes: A method for solving traveling-salesman problems (Operations Research, 1958)"
    url: https://doi.org/10.1287/opre.6.6.791
  - title: "Toth and Vigo: Vehicle Routing, Problems, Methods and Applications (SIAM, 2014)"
    url: https://doi.org/10.1137/1.9781611973594
---

## Why this matters

Planning who delivers what, in which order, is a daily problem for parcel companies, grocery services, home-care providers and field technicians, and small improvements add up: fewer kilometres, less fuel and emissions, more deliveries per driver, happier customers. It's also a perfect case for combining AI techniques: **search** for routes, **constraints** for capacities and time windows, and **machine learning** for predicting travel times and demand. This case study (a fictional bakery chain with realistic numbers) follows one team through the problem.

## The situation

A bakery chain delivers fresh bread every morning from one bakery to shops in its city with one van per area. Drivers plan routes by experience. The company wants shorter, more reliable routes, and a better estimate of arrival times, because shops complain when bread arrives after opening.

## Finding good routes

Finding the shortest round trip through n stops is the travelling salesman problem: the number of possible orders grows factorially, so exact search only works for small n, and real systems use heuristics and local search. The example plans a route through nine shops, comparing the nearest-neighbour heuristic (what experienced drivers often do), **2-opt** local search (repeatedly reverse a segment of the route if that shortens it, after Croes, 1958) and the exact optimum by brute force:

```python
import itertools, math, random
rng = random.Random(8)
depot = (0.0, 0.0)
shops = [(round(rng.uniform(-6, 6), 1), round(rng.uniform(-6, 6), 1)) for _ in range(9)]   # km on a city grid
pts = [depot] + shops
def d(a, b): return math.dist(pts[a], pts[b])
def length(route): return sum(d(a, b) for a, b in zip([0] + route, route + [0]))
def nearest_neighbour():
    left, route, cur = set(range(1, len(pts))), [], 0
    while left:
        cur = min(left, key=lambda j: d(cur, j)); route.append(cur); left.remove(cur)
    return route
def two_opt(route):
    best, improved, swaps = route[:], True, 0
    while improved:
        improved = False
        for i in range(len(best) - 1):
            for j in range(i + 2, len(best) + 1):
                cand = best[:i] + best[i:j][::-1] + best[j:]
                if length(cand) < length(best) - 1e-9: best, improved, swaps = cand, True, swaps + 1
    return best, swaps
nn = nearest_neighbour(); opt2, swaps = two_opt(nn)
best = min(itertools.permutations(range(1, len(pts))), key=lambda r: length(list(r)))
print(f"nearest neighbour : {length(nn):5.1f} km  route {nn}")
print(f"+ 2-opt ({swaps} swaps): {length(opt2):5.1f} km  route {opt2}")
print(f"exact optimum     : {length(list(best)):5.1f} km  (checked {math.factorial(len(shops)):,} orders)")
print(f"saving of 2-opt over nearest neighbour: {1 - length(opt2) / length(nn):.0%}")
print(f"orders to check by brute force for 20 shops: {math.factorial(20):.2e}")
```

```text
nearest neighbour :  35.3 km  route [6, 5, 4, 8, 3, 9, 2, 7, 1]
+ 2-opt (1 swaps):  34.5 km  route [6, 1, 7, 2, 9, 3, 8, 4, 5]
exact optimum     :  34.5 km  (checked 362,880 orders)
saving of 2-opt over nearest neighbour: 2%
orders to check by brute force for 20 shops: 2.43e+18
```

With only nine shops, the nearest-neighbour route is already close: a single 2-opt swap removes its detour and reaches the optimum that brute force confirms, a 2% saving. On larger, messier instances greedy routes typically drift much further from optimal, because the heuristic leaves scattered far-away stops for the end, and local search recovers more. Brute force is hopeless for realistic sizes (20 shops already means more than 10^18 orders), which is why routing software uses heuristics, local search and constraint solvers (such as OR-Tools) that handle capacities, time windows and several vehicles.

## Adding learning and constraints

Distances aren't travel times. The team trained a regression model on six months of GPS logs to predict travel time per road segment by time of day and weather (rush hour around school start doubles some segments). They then added **constraints**: each shop's delivery window (before opening), van capacity in crates, and driver breaks, and solved the full problem with a constraint-based routing solver using predicted times. Learning and search work together: the learned model provides the costs, the search finds the plan.

## Results of a four-week pilot (fictional, illustrative)

| Measure | Driver-planned | AI-planned |
|---|---|---|
| Kilometres per day (5 vans) | 412 | 351 |
| Deliveries after shop opening | 7.5% | 1.8% |
| Mean arrival-time error | ±14 min | ±6 min |
| Driver satisfaction (survey) | — | mixed at first, positive after route tweaks |

Drivers' local knowledge (a loading bay closed on market days, a shop owner who opens early) went into the constraints; the planners kept the right to override and their overrides were reviewed weekly to improve the model.

## Common mistakes

- **Optimising distance** when time windows and travel times matter.
- **Exact methods on large instances**, or naive heuristics where solvers would do much better.
- **Ignoring drivers' knowledge** and the ability to override.
- **Evaluating on one good day** instead of weeks of comparison.
- **No feedback loop** from actual arrival times to the travel-time model.

## Try it

The bakery adds a second product (cakes) that must be delivered in a refrigerated van, and some shops want both. How would you extend the system?

Possible answer: model it as a vehicle routing problem with heterogeneous vehicles: two vehicle types with capacities per product (crates and refrigerated space), shops with demands for each product and their time windows; let the solver decide whether a shop gets two visits (bread van and cake van) or one refrigerated van carrying both if it has space; add constraints for maximum time out of refrigeration; evaluate cost and lateness against the current plan in a pilot before rolling out.

## Summary

- Route planning combines search (heuristics and local search such as 2-opt), constraints (capacities, time windows) and learning (travel-time prediction).
- Exact search is impossible at scale; solvers and local search find near-optimal plans fast.
- Measure results over a meaningful period, include domain experts' knowledge and keep human overrides.

## Key terms

- **Travelling salesman problem:** Finding the shortest tour visiting every stop once.
- **Vehicle routing problem:** Planning routes for several vehicles with constraints.
- **Nearest-neighbour heuristic:** Always going to the closest unvisited stop.
- **2-opt:** Local search that reverses route segments to shorten a tour.
- **Time window:** The period in which a delivery must happen.
