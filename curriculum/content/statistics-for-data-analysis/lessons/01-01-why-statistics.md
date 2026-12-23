---
title: Why statistics
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Explain what statistics is for
  - Distinguish populations, samples, parameters and statistics
  - Recognise types of variables
skills: [descriptive-statistics-probability]
sources:
  - title: "OpenIntro Statistics, chapter 1"
    url: https://www.openintro.org/book/os/
  - title: "Seeing Theory: basic probability and statistics, visually"
    url: https://seeing-theory.brown.edu/
---

## Why this matters

Data is everywhere, but data alone doesn't answer questions. Did the new checkout page really increase sales, or was it a lucky week? Is delivery time in Kazan longer than in Moscow, or is the difference noise? **Statistics** is the set of tools for learning from data when there's variation and uncertainty, and for knowing how sure you can be.

## What statistics does

- **Describe**: summarise what's in the data (averages, spreads, charts).
- **Infer**: draw conclusions about a larger group from a sample, with a measure of uncertainty.
- **Model**: describe relationships ("each extra 100 metres from the metro lowers rent by about 2%") and make predictions.
- **Decide**: support decisions under uncertainty (launch the new page or not).

## Population and sample

- **Population**: everyone or everything you care about: all customers, all deliveries this year.
- **Sample**: the part you actually observe: 500 surveyed customers, last month's deliveries.
- **Parameter**: a number describing the population (the true average delivery time, usually unknown), often written with Greek letters (μ, σ, p).
- **Statistic**: a number computed from the sample (the sample average, x̄), used to **estimate** the parameter.

Different samples give different statistics: that **sampling variability** is why we need inference. A good sample is **representative**; random sampling is the best way to get one.

```python
import random, statistics

random.seed(1)
population = [random.gauss(42, 12) for _ in range(100_000)]   # e.g. delivery times in minutes
print(f"population mean (parameter): {statistics.mean(population):.2f} min")
for i in range(3):
    sample = random.sample(population, 50)
    print(f"sample {i + 1} mean (statistic): {statistics.mean(sample):.2f} min")
```

```text
population mean (parameter): 42.04 min
sample 1 mean (statistic): 45.29 min
sample 2 mean (statistic): 39.75 min
sample 3 mean (statistic): 39.60 min
```

Each sample of 50 gives a slightly different estimate. Statistics tells us how far off such estimates are likely to be.

## Types of variables

| Type | Kind | Examples | Typical summaries |
|---|---|---|---|
| **Numerical, continuous** | Any value in a range | Delivery time, price, temperature | Mean, median, standard deviation |
| **Numerical, discrete** | Counts | Orders per day, children | Mean, median |
| **Categorical, nominal** | Unordered categories | City, payment method | Counts, proportions |
| **Categorical, ordinal** | Ordered categories | Rating 1–5, education level | Median, proportions |

The type decides which summaries, charts and tests make sense: an "average city" is meaningless, and averaging 1–5 ratings needs care.

## Observational data and experiments

- **Observational**: you record what happens (sales data, survey answers). Good for describing and finding associations; weak for proving causes because of **confounding**.
- **Experiment**: you assign a treatment (show version B to random users). Random assignment supports **causal** conclusions.

## Common mistakes

- **Treating a sample as the whole truth**, ignoring sampling variability.
- **Unrepresentative samples** (only customers who answered an email survey).
- **Wrong summaries for the variable type.**
- **Causal claims from observational data.**

## Try it

A café surveys 80 customers who visited on Saturday morning about satisfaction (1–5) and spending. Identify the population, sample, one parameter and one statistic, and the variable types. Is the sample representative?

Possible answer: population: all the café's customers; sample: the 80 Saturday-morning customers; parameter: the true mean spending of all customers; statistic: the mean spending of the 80. Satisfaction is ordinal categorical; spending is continuous numerical. Probably not representative: weekday and evening customers may differ.

## Summary

- Statistics describes data, infers from samples to populations with uncertainty, models relationships and supports decisions.
- Parameters describe populations; statistics computed from samples estimate them and vary from sample to sample.
- Variable type (continuous, discrete, nominal, ordinal) and study type (observational or experiment) decide what you can do.

## Key terms

- **Population / sample:** The whole group / the observed part.
- **Parameter / statistic:** A population value / its sample estimate.
- **Sampling variability:** Differences between estimates from different samples.
- **Categorical / numerical variable:** Categories / numbers.
- **Experiment:** A study where the researcher assigns treatments.
