---
title: Responsible deep learning
module: 6
position: 2
minutes: 30
objectives:
  - Identify sources of bias in data and models and measure them
  - Explain model decisions with suitable tools and know their limits
  - Recognise risks specific to deep learning such as adversarial inputs and generated content
  - Document a model with a model card
skills: [responsible-ml]
sources:
  - title: "Mitchell et al. (2019): Model Cards for Model Reporting"
    url: https://arxiv.org/abs/1810.03993
  - title: "Buolamwini and Gebru (2018): Gender Shades"
    url: https://proceedings.mlr.press/v81/buolamwini18a.html
  - title: "NIST AI Risk Management Framework"
    url: https://www.nist.gov/itl/ai-risk-management-framework
---

## Why this matters

Deep-learning models decide who gets a loan, which X-ray is flagged, what content is removed and what a chatbot tells someone. They learn from human data, including its gaps and prejudices, and they can fail in ways that are hard to see. Building them responsibly is part of the job, and increasingly a legal requirement (for example the EU AI Act).

## Bias: where it comes from

- **Who is in the data.** The Gender Shades study found commercial face-analysis systems had error rates under 1% for lighter-skinned men but up to about 35% for darker-skinned women, because training data was skewed.
- **Labels** reflect the people who made them; historical decisions (who was hired) encode past discrimination.
- **Proxies:** even without a "gender" column, names, postcodes or writing style can stand in for it.
- **Deployment mismatch:** a model trained on hospital scanners in one country used on different machines elsewhere.
- **Language coverage:** many pretrained text models work far worse for languages like Pashto, Dari or Hausa than for English.

**Measure it:** report metrics per group (lesson 6.1 slices), such as error rates, false positive and false negative rates. Fixes include collecting more representative data, re-weighting, adjusting thresholds per use case, and sometimes deciding not to deploy.

## Explaining decisions

- **Saliency maps / Grad-CAM** for images highlight which regions influenced the prediction. Useful to catch a model that classifies "wolf" from snow in the background, or a medical model that reads the hospital's text marker instead of the lungs.
- **Integrated gradients, SHAP** attribute predictions to input features or tokens.
- **Examples:** show the most similar training examples, and the failures.

Limits: explanations can be unstable and look convincing even when wrong. Use them to find problems, not as proof that a model is fair or correct.

## Risks specific to deep learning

- **Adversarial examples:** tiny, invisible changes to an image can flip a prediction; stickers can fool sign detectors. Test robustness when there is an attacker.
- **Prompt injection and jailbreaks** for LLM applications: text in documents or web pages can carry instructions. Never give a model's output direct power over sensitive actions without checks.
- **Hallucination:** LLMs produce fluent, confident, wrong text. Ground answers in sources (RAG), show citations, and keep humans in the loop for important decisions.
- **Privacy:** models can memorise training data, including personal details. Remove personal data you don't need, and follow consent and data-protection law.
- **Generated media:** deepfakes and synthetic text can deceive. Label generated content, and consider misuse before releasing a generative model.
- **Energy and cost:** training large models uses a lot of energy. Prefer fine-tuning existing models, smaller models and efficient inference.

## Model cards

A **model card** is short documentation shipped with a model:

- **Purpose and intended use**, and **uses it is not suitable for**.
- **Training data:** sources, time period, languages, known gaps.
- **Evaluation:** metrics overall and per group, on which test data.
- **Limitations and risks**, and how they're mitigated (for example human review).
- **Version, licence, contact.**

Hugging Face model pages are model cards: read them before using a model, and write one for yours.

## A practical checklist

1. Should this be automated at all? Who could be harmed by errors?
2. Is the data representative of the people affected? Collected with consent?
3. Metrics per group; failure cases reviewed.
4. A human can review and override important decisions; people can appeal.
5. Model card written; monitoring for drift and complaints in place.

## Common mistakes

- **Only overall metrics.**
- **"We don't use sensitive attributes, so it's fair."** Proxies exist.
- **Treating a heatmap as proof** that the model is correct.
- **Letting an LLM act on its own output** (send emails, run commands) without safeguards.

## Try it

1. A CV-screening model trained on 10 years of a company's hiring decisions ranks women lower, though gender isn't an input. Explain how, and what you would do.
2. Grad-CAM shows that your pneumonia model focuses on the corner of X-rays where hospitals print a label. What does that mean?

Possible answers: 1. Past decisions were biased, and the model learned proxies (women's colleges, gaps, certain words). Measure outcomes by gender, remove or neutralise proxies, rethink labels (past hires are not a ground truth of ability), add human review, or don't deploy. 2. The model learned a shortcut: which hospital (with different disease rates) took the scan, not signs of pneumonia. It will fail elsewhere. Crop or mask labels, train on data from many sites, and evaluate on a hospital not seen in training.

## Summary

- Bias enters through data, labels, proxies and deployment mismatch; measure per group and fix or don't deploy.
- Explanation tools find shortcuts but aren't proof.
- Watch for adversarial inputs, prompt injection, hallucination, privacy leaks and misuse of generated media.
- Document models with model cards and keep humans in the loop for important decisions.

## Key terms

- **Bias (in ML):** Systematic errors that disadvantage some groups.
- **Proxy variable:** A feature that indirectly reveals a sensitive attribute.
- **Saliency map / Grad-CAM:** A visual explanation of which image regions influenced a prediction.
- **Adversarial example:** An input changed slightly to cause a wrong prediction.
- **Hallucination:** Fluent but false output from a generative model.
- **Model card:** Standard documentation of a model's purpose, data, evaluation and limits.
