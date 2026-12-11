---
title: Functions, exponentials and logarithms
module: 1
position: 2
minutes: 30
objectives:
  - Describe functions by inputs, outputs and graphs
  - Use exponential and logarithm functions and the rules for logarithms
  - Explain why ML works with log-probabilities
  - Compute the sigmoid and softmax functions
skills: [calculus-for-ml]
sources:
  - title: "OpenStax: Calculus Volume 1, Chapter 1 (Functions and graphs)"
    url: https://openstax.org/books/calculus-volume-1/pages/1-introduction
  - title: "NumPy: Mathematical functions"
    url: https://numpy.org/doc/stable/reference/routines.math.html
---

## Why this matters

A model is a function: numbers in, a prediction out. A handful of functions appear again and again in machine learning: straight lines, exponentials, logarithms, the sigmoid and softmax. Knowing how they behave lets you read model formulas and spot problems such as numbers overflowing.

## Functions

A **function** f assigns one output to each input: f(x) = 3x + 1 gives f(2) = 7. In Python, functions on NumPy arrays work element by element:

```python
import numpy as np

def f(x):
    return 3 * x + 1

x = np.array([-1.0, 0.0, 2.0])
print(f(x))
```

Output:

```text
[-2.  1.  7.]
```

A **linear** function (a straight line) changes by the same amount for each step in x. Most interesting ML functions are **non-linear**.

## Exponentials

The exponential function e^x (written `np.exp(x)`, with e ≈ 2.71828) grows faster and faster:

- e^0 = 1, and e^x is always positive.
- e^(a+b) = e^a × e^b.
- For negative x it shrinks towards 0: e^(−5) ≈ 0.0067.

Exponentials turn any number into a positive one, which is why they're used to make probabilities and positive quantities.

## Logarithms

The natural logarithm ln(x) (`np.log(x)`) is the inverse of e^x: ln(e^x) = x. It's defined only for x > 0. Rules worth knowing:

| Rule | Example |
| --- | --- |
| ln(a × b) = ln(a) + ln(b) | Products become sums |
| ln(a / b) = ln(a) − ln(b) | |
| ln(a^k) = k × ln(a) | Powers become multiplications |
| ln(1) = 0, ln(x) < 0 for 0 < x < 1 | Probabilities have negative logs |

Logarithms of other bases: log₂ (bits, `np.log2`) and log₁₀ (`np.log10`).

## Why ML uses log-probabilities

The probability of many independent events is a product of many small numbers, which quickly becomes too small for a computer to store:

```python
import numpy as np

p = np.full(1000, 0.01)          # 1,000 events, each with probability 0.01
print("product:", np.prod(p))
print("sum of logs:", np.sum(np.log(p)))
```

Output:

```text
product: 0.0
sum of logs: -4605.17018598809
```

The product **underflows** to 0, losing all information. The sum of logarithms is a perfectly ordinary number. That's why ML libraries work with **log-probabilities** and why losses like cross-entropy contain logs (module 5).

## The sigmoid

The **sigmoid** (logistic) function squashes any number into the range 0 to 1, so it can be read as a probability:

σ(z) = 1 / (1 + e^(−z))

```python
import numpy as np

def sigmoid(z):
    return 1 / (1 + np.exp(-z))

for z in [-5, -1, 0, 1, 5]:
    print(z, round(float(sigmoid(z)), 4))
```

Output:

```text
-5 0.0067
-1 0.2689
0 0.5
1 0.7311
5 0.9933
```

σ(0) = 0.5; large positive inputs give values close to 1, large negative ones close to 0. Logistic regression is "linear function, then sigmoid".

## Softmax

For several classes, **softmax** turns a list of scores into probabilities that add up to 1:

softmax(z)ᵢ = e^(zᵢ) / Σⱼ e^(zⱼ)

```python
import numpy as np

def softmax(z):
    z = z - np.max(z)          # for numerical stability; doesn't change the result
    e = np.exp(z)
    return e / e.sum()

scores = np.array([2.0, 1.0, 0.1])
probs = softmax(scores)
print(probs.round(3), probs.sum())
```

Output:

```text
[0.659 0.242 0.099] 1.0
```

Subtracting the largest score first prevents `np.exp` from overflowing for big scores (e^1000 is too large for a float), and it gives the same answer because the common factor cancels.

## Common mistakes

- **Taking the log of 0 or a negative number**: the result is `-inf` or `nan`. Libraries add a tiny value or clip probabilities.
- **Multiplying many probabilities** instead of adding their logs.
- **Exponentiating large numbers** without the max-subtraction trick.
- **Mixing up log bases**: ML formulas usually use the natural log unless they say "bits".

## Try it

1. Using log rules, simplify ln(8) − ln(2) and check with NumPy.
2. Compute softmax([1000, 1001]) without subtracting the maximum. What happens? Then with your `softmax` function.

Possible answers: 1. ln(8/2) = ln(4) ≈ 1.386; `np.log(8) - np.log(2)` gives 1.3863. 2. Without the trick, `np.exp(1000)` overflows to `inf` and the result is `nan` (with a warning). With the trick you get [0.269, 0.731].

## Summary

- Models are functions; NumPy applies functions element by element.
- e^x is always positive; ln is its inverse; logs turn products into sums.
- Work with log-probabilities to avoid underflow.
- Sigmoid maps a score to a probability; softmax maps several scores to probabilities that sum to 1.

## Key terms

- **Exponential function:** e^x, always positive and fast-growing.
- **Natural logarithm:** ln(x), the inverse of e^x.
- **Underflow / overflow:** Numbers too small or too large for the computer's number format.
- **Sigmoid:** σ(z) = 1/(1 + e^(−z)), mapping any number into (0, 1).
- **Softmax:** A function that turns a vector of scores into probabilities.
