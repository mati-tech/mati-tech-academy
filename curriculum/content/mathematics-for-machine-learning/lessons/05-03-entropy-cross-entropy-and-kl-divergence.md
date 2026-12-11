---
title: "Entropy, cross-entropy and KL divergence"
module: 5
position: 3
minutes: 30
objectives:
  - Compute the entropy of a distribution and interpret it as uncertainty
  - Compute cross-entropy and KL divergence between distributions
  - Explain why minimising cross-entropy matches predictions to the data
  - Use entropy to choose decision tree splits
skills: [optimisation-for-ml, probability-for-ml]
sources:
  - title: "Goodfellow, Bengio and Courville: Deep Learning, 3.13 Information theory"
    url: https://www.deeplearningbook.org/contents/prob.html
  - title: "scikit-learn: Decision trees (mathematical formulation)"
    url: https://scikit-learn.org/stable/modules/tree.html#mathematical-formulation
---

## Why this matters

Information theory gives precise meaning to "uncertainty" and "surprise". It's why classification losses are called **cross-entropy**, how decision trees choose splits, and how methods such as variational autoencoders and knowledge distillation compare distributions (with **KL divergence**). A few formulas go a long way.

## Surprise and entropy

An event with probability p carries **information** (surprise) of −log₂(p) bits. A fair coin landing heads: −log₂(0.5) = 1 bit. A one-in-a-million event: about 20 bits.

**Entropy** is the expected surprise of a distribution:

H(P) = −Σ pᵢ · log₂(pᵢ)

It measures uncertainty: 0 when the outcome is certain, largest when all outcomes are equally likely.

```python
import numpy as np

def entropy(p):
    p = np.asarray(p, dtype=float)
    p = p[p > 0]                      # 0 · log 0 is taken as 0
    return -np.sum(p * np.log2(p)) + 0.0    # + 0.0 avoids printing -0.000

for name, p in [("fair coin", [0.5, 0.5]), ("biased coin", [0.9, 0.1]),
                ("certain", [1.0, 0.0]), ("fair die", [1/6] * 6)]:
    print(f"{name:12s} H = {entropy(p):.3f} bits")
```

Output:

```text
fair coin    H = 1.000 bits
biased coin  H = 0.469 bits
certain      H = 0.000 bits
fair die     H = 2.585 bits
```

A fair die (log₂ 6 ≈ 2.585 bits) is more uncertain than a fair coin; a biased coin is less uncertain than a fair one. In ML code, natural logs are usual, giving entropy in "nats" instead of bits; only the units change.

## Cross-entropy

If the true distribution is P but we use a model distribution Q, the **cross-entropy** is:

H(P, Q) = −Σ pᵢ · log(qᵢ)

It's the average surprise when events come from P but we expect Q. It's always at least H(P), and equals it only when Q = P.

For a single labelled example, P is "one-hot": probability 1 on the true class, 0 elsewhere. Then H(P, Q) = −log(q_true), exactly the classification loss from lesson 5.1. Minimising average cross-entropy pushes the model's predicted distribution towards the true labels.

## KL divergence

The **Kullback–Leibler divergence** measures how much worse Q is than P itself:

KL(P ‖ Q) = Σ pᵢ · log(pᵢ / qᵢ) = H(P, Q) − H(P)

- KL ≥ 0, and KL = 0 only when Q = P.
- It's **not symmetric**: KL(P ‖ Q) ≠ KL(Q ‖ P) in general, so it isn't a true distance.
- Since H(P) doesn't depend on the model, minimising cross-entropy is the same as minimising KL(P ‖ Q).

```python
import numpy as np

P = np.array([0.7, 0.2, 0.1])          # "true" distribution
Q = np.array([0.5, 0.3, 0.2])          # model's distribution

H_P = -np.sum(P * np.log(P))
H_PQ = -np.sum(P * np.log(Q))
KL_PQ = np.sum(P * np.log(P / Q))
KL_QP = np.sum(Q * np.log(Q / P))
print(f"H(P) = {H_P:.4f}, H(P,Q) = {H_PQ:.4f}, KL(P||Q) = {KL_PQ:.4f}, KL(Q||P) = {KL_QP:.4f}")
```

Output:

```text
H(P) = 0.8018, H(P,Q) = 0.8869, KL(P||Q) = 0.0851, KL(Q||P) = 0.0920
```

H(P, Q) − H(P) equals KL(P ‖ Q), and the two KL directions differ.

## Entropy in decision trees

A decision tree chooses the split that most reduces the entropy of the labels (the **information gain**). A node with 50 spam and 50 not-spam emails has entropy 1 bit. If a split creates one child with 40 spam / 5 not-spam and another with 10 spam / 45 not-spam, both children are much purer, so the weighted average entropy drops: that's a good split. scikit-learn uses the Gini impurity by default and entropy with `criterion="entropy"`; both measure impurity similarly.

## Common mistakes

- **Computing log(0)**: handle zero probabilities (0·log 0 = 0) or clip.
- **Mixing log bases** between formulas.
- **Treating KL as symmetric.**
- **Thinking low entropy means "correct"**: a model can be confidently wrong (low entropy predictions, high cross-entropy).

## Try it

1. Compute the entropy (in bits) of a distribution [0.25, 0.25, 0.25, 0.25]. Why is it a whole number?
2. In the decision tree example, compute the entropy of each child and the information gain of the split.

Possible answers: 1. 2 bits: four equally likely outcomes need exactly two yes/no questions. 2. Child 1 (40/5, 45 emails): H ≈ 0.503; child 2 (10/45, 55 emails): H ≈ 0.684. Weighted average: 0.45·0.503 + 0.55·0.684 ≈ 0.603. Information gain ≈ 1 − 0.603 = 0.397 bits.

## Summary

- Surprise is −log p; entropy is expected surprise, measuring uncertainty.
- Cross-entropy H(P, Q) is the average surprise using model Q for data from P; with one-hot labels it's the classification loss.
- KL(P ‖ Q) = H(P, Q) − H(P) ≥ 0, not symmetric; minimising cross-entropy minimises KL.
- Decision trees pick splits that maximise information gain.

## Key terms

- **Entropy:** The expected information (uncertainty) of a distribution.
- **Cross-entropy:** Expected surprise when using one distribution to describe another.
- **KL divergence:** The extra surprise from using Q instead of the true P.
- **Information gain:** The reduction in entropy from a split.
- **Bit / nat:** Units of information with log base 2 / natural log.
