---
title: Bias, confounding and p-hacking
module: 4
position: 2
minutes: 30
objectives:
  - Recognise confounding and common biases
  - Explain how p-hacking and HARKing distort results
  - Apply safeguards against them
skills: [research-data-analysis]
sources:
  - title: "Simmons, Nelson and Simonsohn (2011): False-positive psychology"
    url: https://doi.org/10.1177/0956797611417632
  - title: "Ioannidis (2005): Why most published research findings are false"
    url: https://doi.org/10.1371/journal.pmed.0020124
  - title: "Catalogue of Bias (University of Oxford)"
    url: https://catalogofbias.org/
---

## Why this matters

Most bad research isn't fraud: it's honest researchers making many small, reasonable-looking choices that push results towards what they hoped to find. Knowing these traps, and putting safeguards in place before you analyse, is what makes your conclusions trustworthy.

## Confounding and spurious relationships

A **confounder** affects both the supposed cause and the outcome (lesson 2.1). Classic examples: ice cream sales and drownings both rise in summer (temperature); cities with more police have more crime (city size). **Reverse causation** is another trap: do happy employees perform well, or does performing well make them happy?

Defences: randomise; measure likely confounders and adjust for them (regression, stratification, matching); think through causal diagrams (DAGs) before analysis; avoid causal language for observational results.

## Common biases

| Bias | What happens | Example |
|---|---|---|
| **Selection bias** | The sample differs systematically from the population | Surveying only active forum users about a product |
| **Survivorship bias** | Only "survivors" are visible | Studying successful start-ups to learn what makes start-ups succeed |
| **Confirmation bias** | Seeking or favouring evidence for what you believe | Checking only the runs where your model did well |
| **Measurement bias** | Systematic error in measurement | A sensor that reads high in heat |
| **Non-response bias** | Those who respond differ from those who don't | Satisfied customers ignore the survey |
| **Publication bias** | Positive results get published | A literature full of "it works" |

## p-hacking and the garden of forking paths

**p-hacking** means trying analyses until one gives p < 0.05: adding or removing outliers, trying different outcome measures, subgroups or covariates, or collecting more data and testing again. Each step seems defensible, but together they make false positives very likely. Simmons and colleagues (2011) showed that a few such flexible choices can push the false-positive rate from 5% to over 60%.

```python
import random
from scipy import stats

def one_study(rng, n=20, outcomes=4):
    """No real effect exists. The researcher measures 4 outcomes, tries removing outliers,
    and also tries a subgroup. Any p < 0.05 gets reported."""
    for _ in range(outcomes):
        a = [rng.gauss(0, 1) for _ in range(n)]
        b = [rng.gauss(0, 1) for _ in range(n)]
        variants = [(a, b),
                    ([x for x in a if abs(x) < 2], [x for x in b if abs(x) < 2]),    # "remove outliers"
                    (a[: n // 2], b[: n // 2])]                                    # "look at one subgroup"
        if any(stats.ttest_ind(x, y).pvalue < 0.05 for x, y in variants):
            return True
    return False

rng = random.Random(3)
studies = 2000
honest = sum(stats.ttest_ind([rng.gauss(0, 1) for _ in range(20)], [rng.gauss(0, 1) for _ in range(20)]).pvalue < 0.05
             for _ in range(studies))
hacked = sum(one_study(rng) for _ in range(studies))
print(f"one planned test:      {honest / studies:.1%} false positives")
print(f"flexible analysis:     {hacked / studies:.1%} false positives (there is never a real effect)")
```

```text
one planned test:      6.0% false positives
flexible analysis:     37.0% false positives (there is never a real effect)
```

Related practices:

- **HARKing** (hypothesising after the results are known): presenting a hypothesis invented after seeing the data as if it had been predicted.
- **Optional stopping**: checking p-values as data comes in and stopping when significant.
- **Selective reporting**: reporting only the outcomes or experiments that "worked".

## Safeguards

- **Preregister** hypotheses, outcomes, exclusion rules, sample size and analysis.
- If you explore, **say so**, and confirm on new data.
- Correct for **multiple comparisons**.
- Report **all** conditions, measures and exclusions ("We report all measures…").
- Use **blinding** in data collection and, where possible, analysis.
- Prefer **effect sizes and CIs** and replicate important findings.
- In ML, keep a **held-out test set** that you evaluate on once.

## Common mistakes

- **Adding "just a few more participants"** after a near-significant result.
- **Dropping inconvenient outliers** without a pre-stated rule.
- **Subgroup fishing** ("it worked for left-handed women over 40").
- **Not reporting failed experiments.**
- **Causal claims from correlations.**

## Try it

A team tested 20 UI variations against the current design and reports the one with p = 0.03 as a "proven improvement". What's wrong, and what should they do?

Possible answer: with 20 comparisons at α = 0.05, about one false positive is expected even if nothing works. They should correct for multiple comparisons (for example Bonferroni: α = 0.05/20 = 0.0025), report all 20 results, and rerun a fresh experiment comparing only the winning variant with the current design.

## Summary

- Confounding, reverse causation and biases such as selection and survivorship produce false conclusions.
- p-hacking, HARKing, optional stopping and selective reporting inflate false positives far beyond 5%.
- Preregister, label exploration, correct for multiple tests, report everything, and replicate.

## Key terms

- **p-hacking:** Trying analyses until one is statistically significant.
- **HARKing:** Hypothesising after results are known.
- **Garden of forking paths:** The many possible analysis choices that inflate false positives.
- **Survivorship bias:** Drawing conclusions only from cases that survived a selection process.
- **Optional stopping:** Ending data collection when results become significant.
- **Reverse causation:** The outcome actually causes the supposed cause.
