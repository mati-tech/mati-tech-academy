---
title: Adversarial search and games
module: 2
position: 2
minutes: 45
objectives:
  - Apply minimax
  - Prune with alpha-beta
  - Explain Monte Carlo tree search
skills: [ai-search-reasoning]
sources:
  - title: "Russell and Norvig: AIMA, chapter 5 (adversarial search and games)"
    url: https://aima.cs.berkeley.edu/
  - title: "Knuth and Moore: An analysis of alpha-beta pruning (Artificial Intelligence, 1975)"
    url: https://doi.org/10.1016/0004-3702(75)90019-3
  - title: "Silver et al.: Mastering the game of Go with deep neural networks and tree search (Nature, 2016)"
    url: https://doi.org/10.1038/nature16961
---

## Why this matters

When another agent works against you (an opponent in a game, a competitor in an auction, an attacker against a defence), planning must account for its replies. Game-playing has driven AI research for decades: Deep Blue's chess victory in 1997 used deep **minimax** search with **alpha-beta pruning**, and AlphaGo's Go victory in 2016 combined **Monte Carlo tree search** with neural networks. The same ideas apply to security planning, negotiation and any setting where you must anticipate an adversary.

## Minimax

In a two-player, zero-sum, perfect-information game, **MAX** chooses moves to maximise the final score and **MIN** to minimise it. **Minimax** computes each position's value recursively: at MAX's turn, the maximum over children; at MIN's turn, the minimum; at the end of the game, the result. Playing the move with the best minimax value is optimal against a perfect opponent.

## Alpha-beta pruning

Many branches can't change the decision: once MAX has found a move worth at least α, any MIN reply that already guarantees MAX less than α makes that branch irrelevant. **Alpha-beta** tracks the bounds α and β and skips such branches, returning the same result as minimax with far fewer positions examined; with good move ordering it can search about twice as deep in the same time.

The example solves tic-tac-toe from the empty board with plain minimax and with alpha-beta, counting positions visited, then shows the best opening move values:

```python
lines = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]
def winner(b):
    for a, c, d in lines:
        if b[a] != " " and b[a] == b[c] == b[d]: return b[a]
    return None
count = 0
def minimax(b, player):
    global count; count += 1
    w = winner(b)
    if w: return 1 if w == "X" else -1
    if " " not in b: return 0
    vals = [minimax(b[:i] + player + b[i+1:], "O" if player == "X" else "X") for i in range(9) if b[i] == " "]
    return max(vals) if player == "X" else min(vals)
def alphabeta(b, player, alpha=-2, beta=2):
    global count; count += 1
    w = winner(b)
    if w: return 1 if w == "X" else -1
    if " " not in b: return 0
    order = sorted([i for i in range(9) if b[i] == " "], key=lambda i: (i != 4, i not in (0, 2, 6, 8)))   # centre, corners first
    for i in order:
        v = alphabeta(b[:i] + player + b[i+1:], "O" if player == "X" else "X", alpha, beta)
        if player == "X": alpha = max(alpha, v)
        else: beta = min(beta, v)
        if alpha >= beta: break                                  # prune the remaining moves
    return alpha if player == "X" else beta
empty = " " * 9
count = 0; v1 = minimax(empty, "X"); n1 = count
count = 0; v2 = alphabeta(empty, "X"); n2 = count
print(f"minimax:    value {v1:+d} (0 = draw with perfect play), positions visited {n1:,}")
print(f"alpha-beta: value {v2:+d}, positions visited {n2:,} ({n2 / n1:.1%} of minimax)")
names = {0: "corner", 1: "edge", 4: "centre"}
for i in (0, 1, 4):
    count = 0; val = alphabeta(empty[:i] + "X" + empty[i+1:], "O")
    print(f"opening in the {names[i]:6}: value {val:+d}")
```

```text
minimax:    value +0 (0 = draw with perfect play), positions visited 549,946
alpha-beta: value +0, positions visited 7,275 (1.3% of minimax)
opening in the corner: value +0
opening in the edge  : value +0
opening in the centre: value +0
```

Tic-tac-toe is a draw with perfect play, and every opening move keeps the draw. Alpha-beta proves this while visiting only a small fraction of the positions plain minimax examines, because good move ordering (centre and corners first) finds strong moves early and lets it prune most of the tree.

## Larger games

- **Depth-limited search with an evaluation function**: chess programs can't search to the end, so they stop at a depth and estimate the position (material, mobility, king safety, or a neural network as in modern engines).
- **Monte Carlo tree search (MCTS)**: instead of evaluating every branch, play many simulated games ("rollouts"), and grow the tree toward moves that win often, balancing **exploration** and **exploitation** (the UCT formula). AlphaGo and AlphaZero replaced random rollouts with neural networks that suggest moves and evaluate positions.
- **Games of chance and hidden information** (backgammon, poker) use expectimax, sampling and game-theoretic methods (counterfactual regret minimisation in poker programs).

## Common mistakes

- **Assuming the opponent plays badly** (minimax assumes the best opponent; real opponents differ).
- **Poor move ordering**, wasting alpha-beta's potential.
- **Evaluating positions inconsistently** at different depths (the horizon effect).
- **Brute force in huge games** where sampling (MCTS) is needed.
- **Ignoring time limits**: use iterative deepening to always have a move ready.

## Try it

Why does alpha-beta return exactly the same value as minimax, even though it skips branches?

Possible answer: it only skips a branch after proving that the branch can't affect the decision at the root: if MIN can already force a value of at most β' below the α that MAX is guaranteed elsewhere, MAX will never choose that branch, so its exact value doesn't matter. Everything that could change the minimax value is still examined, so the result is identical; only the amount of work changes.

## Summary

- Minimax computes optimal play in two-player zero-sum games by alternating max and min.
- Alpha-beta prunes branches that can't affect the decision, with the same result and far less work, especially with good move ordering.
- Large games use evaluation functions, iterative deepening and Monte Carlo tree search, often guided by neural networks.

## Key terms

- **Zero-sum game:** One player's gain is the other's loss.
- **Minimax:** Choosing moves assuming the opponent plays optimally.
- **Alpha-beta pruning:** Skipping branches that can't change the minimax decision.
- **Evaluation function:** An estimate of a position's value.
- **Monte Carlo tree search:** Growing a game tree using simulated playouts.
