---
title: Variables, measurement and validity
module: 2
position: 2
minutes: 30
objectives:
  - Define variables and operationalise concepts
  - Assess reliability and validity
  - Identify threats to internal and external validity
skills: [research-design-methods]
sources:
  - title: "Research Methods Knowledge Base: Measurement"
    url: https://conjointly.com/kb/measurement-in-research/
  - title: "Wikipedia: Internal validity"
    url: https://en.wikipedia.org/wiki/Internal_validity
---

## Why this matters

You can't study "code quality", "student engagement" or "road safety" directly: you measure something concrete that stands for them. If the measure is noisy or measures the wrong thing, even a perfect design gives wrong answers. Validity is how researchers ask "are we measuring and concluding the right thing?"

## Variables

- **Independent variable** (predictor, treatment): what you manipulate or compare (feedback timing).
- **Dependent variable** (outcome): what you measure (exercises completed).
- **Control variables**: held constant or measured to adjust for (prior programming experience).
- **Confounders**: affect both, and must be controlled or randomised away.
- **Moderators** change the strength of an effect (feedback helps beginners more); **mediators** explain how it works (feedback → fewer stuck moments → more completion).

Variables have **levels of measurement**: nominal (categories: language used), ordinal (ranked: satisfaction 1–5), interval (equal steps, no true zero: temperature °C) and ratio (true zero: time in seconds). The level limits which statistics make sense.

## Operationalisation

**Operationalising** means defining a concept by how you measure it:

| Concept | Possible operationalisation | Weakness |
|---|---|---|
| Code quality | Defects per 1000 lines found in 6 months | Depends on testing effort |
| Engagement | Minutes active per week on the platform | Idle tabs count as "active" |
| Usability | System Usability Scale (SUS) score | Self-reported |
| Model accuracy | Macro-F1 on a held-out test set | Test set may not match real use |

Using **several measures** of one concept (triangulation) and **validated instruments** (established questionnaires such as SUS or NASA-TLX) improves trust.

## Reliability and validity

- **Reliability**: does the measure give **consistent** results? Test–retest, agreement between raters (Cohen's kappa), internal consistency of questionnaire items (Cronbach's alpha).
- **Validity**: does it measure **what it claims**? A bathroom scale that always reads 2 kg heavy is reliable but not valid.

Types of validity:

| Type | Question |
|---|---|
| **Construct** | Does the measure capture the concept? |
| **Internal** | Is the cause–effect conclusion justified within the study? |
| **External** | Do results generalise to other people, settings and times? |
| **Statistical conclusion** | Were the statistics appropriate and powerful enough? |

## Threats to internal validity

- **Confounding** and **selection** (groups differ from the start).
- **History**: something else happened at the same time (a holiday during your study).
- **Maturation**: participants change naturally (students improve anyway).
- **Testing**: taking a pre-test changes post-test results.
- **Instrumentation**: the measure changed (logging was fixed halfway).
- **Attrition**: people drop out unevenly between groups.
- **Regression to the mean**: extreme scores tend to be less extreme next time.
- **Experimenter and participant expectations** (Hawthorne effect, placebo); use blinding where possible.

External validity is threatened by unrepresentative samples (only your university's students, only one dataset) and artificial settings.

## Common mistakes

- **Measuring what's easy** rather than what matters (lines of code as productivity).
- **Inventing a questionnaire** when a validated one exists.
- **Changing the measure mid-study.**
- **Ignoring attrition**, especially when it differs between groups.
- **Generalising from a narrow sample** without saying so.

## Try it

A study claims a new IDE plugin "improves developer productivity" based on the number of commits per day in the two weeks after installation. List three validity problems.

Possible answer: construct validity (commits per day doesn't measure productivity: commits can be smaller and more frequent); no control group, so history and maturation threats (a sprint deadline or growing familiarity with the project); selection (enthusiastic developers chose to install it); a novelty effect over only two weeks limits generalisation.

## Summary

- Identify independent, dependent, control, confounding, moderating and mediating variables, and their measurement levels.
- Operationalise concepts carefully, using validated instruments and several measures.
- Check reliability and construct, internal, external and statistical validity, and design against common threats.

## Key terms

- **Independent variable:** The variable manipulated or compared.
- **Dependent variable:** The outcome measured.
- **Operationalisation:** Defining a concept by how it's measured.
- **Reliability:** Consistency of a measure.
- **Construct validity:** Whether a measure captures the intended concept.
- **Internal / external validity:** Justification of causal conclusions / generalisability.
