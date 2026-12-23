---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Analyse a dataset end to end
  - Show the course outcomes in a final quiz
skills: [descriptive-statistics-probability, statistical-inference, regression-modelling]
sources:
  - title: "OpenIntro Statistics"
    url: https://www.openintro.org/book/os/
  - title: "SciPy statistics reference"
    url: https://docs.scipy.org/doc/scipy/reference/stats.html
---

## You've reached the end

You can now analyse data statistically: describe and visualise distributions; reason with probability, Bayes' theorem and common distributions; understand sampling and the central limit theorem; build confidence intervals; run and interpret hypothesis tests and know their errors and power; compare groups; measure correlation and fit linear, multiple and logistic regressions; analyse categorical data; design and analyse A/B tests; use the bootstrap and permutation tests; think in Bayesian terms; and avoid the classic traps when reporting. The final quiz checks the ideas; the capstone asks you to analyse a real dataset and report it.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Describing data | Tell parameters from statistics; choose mean or median; read histograms and box plots |
| 2. Probability | Apply probability rules and Bayes; use binomial, Poisson and normal; compute standard errors |
| 3. Inference | Build t and Wilson intervals; run tests with power in mind; compare groups correctly |
| 4. Relationships | Interpret correlation; fit and check regressions; read odds ratios |
| 5. Applied methods | Run chi-squared tests; plan and analyse A/B tests; bootstrap any statistic |
| 6. Thinking statistically | Update beliefs with Bayes; spot Simpson's paradox and multiple-testing traps; report honestly |

## An analysis end to end

Before the quiz, plan this one: "Does free delivery increase average order value?" You have a month of orders in which free delivery was offered to a **random half** of users.

1. **Describe**: plot order values by group (skewed, so report medians and IQRs too); check group sizes for sample ratio mismatch.
2. **Estimate**: difference in mean order value with a Welch CI, and a bootstrap CI for the median difference.
3. **Test**: Welch's t-test (planned in advance) and, as a check, a permutation test.
4. **Model**: a regression adding city and new-versus-returning customer to improve precision and check consistency across segments (exploratory).
5. **Guardrails**: delivery costs and margin per order.
6. **Report**: the effect with its CI in roubles, what it means for profit, limitations (one month, novelty effects), and the code.

## Where to go next

- **Courses here:** Data Analysis with pandas, Data Visualisation and Dashboards, Machine Learning Foundations, Research Methods and Scientific Writing.
- **Reading:** *OpenIntro Statistics* (free), *Statistical Rethinking* (McElreath) for Bayesian modelling, *Trustworthy Online Controlled Experiments* for A/B testing.
- **Practice:** analyse open data (data.mos.ru, Kaggle, data.gov) and publish notebooks; replicate an analysis from a paper.

## Key terms

- **Standard error:** Uncertainty of an estimate.
- **Confidence interval:** A range of plausible values for a parameter.
- **p-value:** Probability of results at least this extreme under the null hypothesis.
- **Regression coefficient:** Change in the outcome per unit of a predictor.
- **Bootstrap:** Resampling to estimate uncertainty.
