---
title: Maximum likelihood estimation
module: 5
position: 2
minutes: 30
objectives:
  - Explain the likelihood of parameters given data
  - Find maximum likelihood estimates numerically and by calculus
  - Show that normal noise leads to MSE and Bernoulli outcomes lead to cross-entropy
  - Recognise the limits of maximum likelihood with little data
skills: [optimisation-for-ml, probability-for-ml]
sources:
  - title: "Deisenroth, Faisal and Ong: Mathematics for Machine Learning, 8.3 Parameter estimation"
    url: https://mml-book.github.io/
  - title: "Goodfellow, Bengio and Courville: Deep Learning, 5.5 Maximum likelihood estimation"
    url: https://www.deeplearningbook.org/contents/ml.html
---

## Why this matters

Where do loss functions come from? Why squared error for regression and cross-entropy for classification? Both follow from one principle: **choose the parameters that make the observed data most probable**. That's maximum likelihood estimation (MLE), the idea behind most statistical models and the training of neural networks.

## Likelihood

Suppose a coin lands heads 7 times in 10 flips. For a candidate probability of heads θ, the probability of this data (in this order) is:

L(θ) = θ⁷ · (1 − θ)³

Viewed as a function of θ, with the data fixed, this is the **likelihood**. It's not a probability distribution over θ; it measures how well each θ explains the data. The **maximum likelihood estimate** is the θ with the largest L(θ).

We usually maximise the **log-likelihood** instead, ln L(θ) = 7·ln θ + 3·ln(1 − θ): the log turns products into sums (lesson 1.2) and has its maximum at the same θ.

```python
import numpy as np

theta = np.linspace(0.01, 0.99, 99)
log_lik = 7 * np.log(theta) + 3 * np.log(1 - theta)
best = theta[np.argmax(log_lik)]
print("MLE of theta:", round(best, 2))
for t in [0.3, 0.5, 0.7, 0.9]:
    print(f"theta = {t}: log-likelihood = {7 * np.log(t) + 3 * np.log(1 - t):.3f}")
```

Output:

```text
MLE of theta: 0.7
theta = 0.3: log-likelihood = -9.498
theta = 0.5: log-likelihood = -6.931
theta = 0.7: log-likelihood = -6.109
theta = 0.9: log-likelihood = -7.645
```

With calculus: set the derivative to zero, 7/θ − 3/(1 − θ) = 0, so θ = 7/10. The MLE is simply the observed share of heads, as intuition suggests.

## From likelihood to loss

Training minimises a loss, so we minimise the **negative log-likelihood (NLL)**. Two famous cases:

**Bernoulli outcomes → cross-entropy.** A classifier predicts p = P(y = 1). The likelihood of one label is p^y·(1 − p)^(1−y). Its negative log is

−[y·ln p + (1 − y)·ln(1 − p)]

which is exactly binary cross-entropy (lesson 5.1). Training a logistic regression with cross-entropy **is** maximum likelihood.

**Normal noise → MSE.** Assume y = prediction + noise, where the noise is normal with standard deviation σ. The density of one observation is proportional to exp(−(y − ŷ)²/(2σ²)). Its negative log is (y − ŷ)²/(2σ²) plus a constant. Summing over examples and dropping constants, minimising the NLL means minimising Σ(y − ŷ)²: **mean squared error**. (Laplace-distributed noise, with heavier tails, leads to MAE in the same way.)

Let's check that the mean is the MLE of a normal distribution's centre:

```python
import numpy as np

rng = np.random.default_rng(2)
data = rng.normal(loc=5.0, scale=2.0, size=500)

mus = np.linspace(3, 7, 401)
nll = [np.sum((data - mu) ** 2) / (2 * 2.0 ** 2) for mu in mus]   # constant terms dropped
print("mu with lowest NLL:", round(mus[np.argmin(nll)], 2))
print("sample mean:       ", round(data.mean(), 2))
```

Output:

```text
mu with lowest NLL: 4.89
sample mean:        4.89
```

## Limits of maximum likelihood

- **Little data, extreme answers:** a coin with 3 heads in 3 flips gives θ̂ = 1, "it can never land tails". Adding a prior (Bayesian estimation, or **MAP**, maximum a posteriori) or smoothing (adding pseudo-counts, as in Naive Bayes) gives more sensible estimates.
- **Overfitting:** with many parameters, the likelihood can be pushed very high on training data. **Regularisation**, such as adding λ·Σw² to the loss (ridge), corresponds to MAP with a normal prior on the weights.
- **Wrong model:** MLE finds the best parameters for the model you chose; if the model's assumptions are wrong, the "best" parameters can still be poor.

## Common mistakes

- **Calling the likelihood a probability of the parameters.** It's the probability of the data given the parameters.
- **Maximising the likelihood directly** with products of many small numbers instead of the log-likelihood.
- **Forgetting the sign:** maximise log-likelihood = minimise negative log-likelihood.
- **Trusting MLE from tiny samples.**

## Try it

1. A die is rolled 60 times and shows six 15 times. What's the MLE of P(six)?
2. Show with calculus that for n Bernoulli observations with k ones, the MLE is k/n. (Start from k·ln θ + (n − k)·ln(1 − θ).)

Possible answers: 1. 15/60 = 0.25. 2. The derivative is k/θ − (n − k)/(1 − θ); setting it to 0 gives k(1 − θ) = (n − k)θ, so θ = k/n.

## Summary

- The likelihood measures how probable the observed data is for given parameters; MLE maximises it.
- Use the log-likelihood; minimise the negative log-likelihood as a loss.
- Bernoulli likelihood gives cross-entropy; normal noise gives MSE.
- With little data or many parameters, add priors or regularisation (MAP).

## Key terms

- **Likelihood:** The probability (or density) of the observed data as a function of the parameters.
- **Maximum likelihood estimate (MLE):** The parameter values that maximise the likelihood.
- **Negative log-likelihood (NLL):** −ln of the likelihood, used as a loss.
- **MAP estimation:** Maximising likelihood × prior.
- **Regularisation:** Adding a penalty to the loss to prefer simpler parameters.
