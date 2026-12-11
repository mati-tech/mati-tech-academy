---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Connect calculus, probability and optimisation in one worked example
  - Show the course outcomes in a final quiz
skills: [calculus-for-ml, probability-for-ml, optimisation-for-ml]
sources:
  - title: "Deisenroth, Faisal and Ong: Mathematics for Machine Learning"
    url: https://mml-book.github.io/
  - title: "Goodfellow, Bengio and Courville: Deep Learning, Part I"
    url: https://www.deeplearningbook.org/
---

## You've reached the end

You started by trying values of w by hand. Now you can explain where loss functions come from, compute their gradients, minimise them with gradient descent and its modern variants, reason with probabilities and distributions, quantify uncertainty, and backpropagate through a network. This lesson connects the pieces; then the final quiz, and the capstone.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Functions and change | Use exp, log, sigmoid and softmax; work with log-probabilities; estimate derivatives |
| 2. Calculus for learning | Apply the chain rule; compute gradients; implement gradient descent and tune the learning rate |
| 3. Probability | Compute conditional probabilities; apply Bayes' theorem; compute expectation and variance |
| 4. Distributions and statistics | Use common distributions; build confidence intervals and bootstrap; interpret correlation |
| 5. Learning as optimisation | Choose losses; derive them from maximum likelihood; use entropy, cross-entropy and KL |
| 6. Putting it together | Backpropagate by hand; use mini-batches, momentum, Adam and schedules; read training curves |

## Everything in one example: logistic regression

1. **Model** (module 1): p = σ(w·x + b), a probability between 0 and 1.
2. **Probability model** (modules 3 and 5): labels are Bernoulli with probability p; maximum likelihood gives the **binary cross-entropy** loss.
3. **Gradient** (module 2, chain rule): for one example, dL/dw = (p − y)·x and dL/db = p − y. The sigmoid's derivative cancels neatly with the log in the loss.
4. **Optimisation** (modules 2 and 6): mini-batch gradient descent or Adam.
5. **Evaluation** (module 4): accuracy on a test set, with a confidence interval.

```python
import numpy as np

rng = np.random.default_rng(0)
n = 400
x = rng.normal(0, 1, n)
y = (rng.random(n) < 1 / (1 + np.exp(-(3 * x - 1)))).astype(float)   # true w = 3, b = -1
x_train, y_train, x_test, y_test = x[:300], y[:300], x[300:], y[300:]

w = b = 0.0
for _ in range(2000):
    p = 1 / (1 + np.exp(-(w * x_train + b)))
    w -= 0.5 * np.mean((p - y_train) * x_train)
    b -= 0.5 * np.mean(p - y_train)

p_test = 1 / (1 + np.exp(-(w * x_test + b)))
acc = np.mean((p_test > 0.5) == y_test)
se = np.sqrt(acc * (1 - acc) / len(y_test))
print(f"learned w = {w:.2f}, b = {b:.2f}")
print(f"test accuracy {acc:.2f}, 95% CI [{acc - 1.96 * se:.2f}, {acc + 1.96 * se:.2f}]")
```

Output:

```text
learned w = 2.63, b = -0.89
test accuracy 0.88, 95% CI [0.82, 0.94]
```

The learned parameters are close to the true ones (3 and −1), with differences due to the finite, noisy sample. That's sampling variability again.

## Where to go next

- **Linear algebra** in depth (vectors, matrices, eigenvalues, SVD), the other pillar of ML maths.
- **Machine learning** and **deep learning** courses, where these ideas run at scale.
- **Statistics**: hypothesis testing and experimental design (A/B tests).

## Common mistakes to avoid from now on

- Multiplying many probabilities instead of adding logs.
- Ignoring base rates.
- Reporting scores without uncertainty.
- Reading correlation as causation.
- Learning rates chosen without looking at the loss curve.

## Try it

Change the true parameters in the example to w = 0.5 (a weak relationship). What happens to the test accuracy, and why?

Possible answer: with the same seed, accuracy drops from 0.88 to about 0.71, no better than always predicting the most common class (0.72 of this test set), because with a weak relationship x carries little information about y: the probabilities stay near 0.5 and many labels are essentially random. The model isn't broken; the problem is harder.

## Summary

- ML training = a probabilistic model + a likelihood-based loss + gradients via the chain rule + an optimiser + honest evaluation.
- The same ideas run from logistic regression to large neural networks.

## Key terms

- **Logistic regression:** A model that predicts probabilities with σ(w·x + b), trained with cross-entropy.
- **End-to-end:** From model definition to evaluation in one workflow.
