---
title: Responsible and data-informed products
module: 6
position: 2
minutes: 35
objectives:
  - Handle privacy, accessibility and ethics
  - Use AI features responsibly
  - Balance data with judgement
skills: [product-discovery, product-metrics-experimentation]
sources:
  - title: "W3C: Web Content Accessibility Guidelines (WCAG) 2.2"
    url: https://www.w3.org/TR/WCAG22/
  - title: "NIST AI Risk Management Framework"
    url: https://www.nist.gov/itl/ai-risk-management-framework
  - title: "Google PAIR: People + AI Guidebook"
    url: https://pair.withgoogle.com/guidebook/
---

## Why this matters

Products shape people's lives: what they see, what they pay, whether they can use a service at all. Decisions made casually by product teams (collecting extra data "just in case", shipping an inaccessible checkout, letting an AI feature make confident mistakes) can harm users, break laws and destroy trust. Product managers are well placed to make responsibility part of normal decisions, not an afterthought.

## Privacy

- Collect only what you need (**data minimisation**), explain clearly why, and let people control it.
- Know the rules: GDPR in the EU, 152-FZ in Russia (with localisation of Russian citizens' data, consent as a separate document since September 2025, and notification duties), sector rules for health and finance.
- Work with legal and the data protection officer early; run a data protection impact assessment for risky processing (GRC course lesson 4.1).
- Privacy can be a product advantage: clear settings, data export and deletion are features customers value.

## Accessibility

About 1 in 6 people worldwide has a significant disability (WHO estimate), and everyone has temporary or situational limitations (a broken arm, bright sunlight, a noisy train). Accessible products follow **WCAG 2.2** (perceivable, operable, understandable, robust): keyboard navigation, screen-reader support, sufficient colour contrast, captions, clear language, no reliance on colour alone. Many countries require accessibility for public services and increasingly for private ones (the European Accessibility Act applies to many products and services from June 2025). Build it into design systems and acceptance criteria rather than auditing at the end.

## AI features

AI can create great value and new risks:

- **Errors stated confidently** (hallucinations): design for verification (show sources, let users edit), and don't use AI alone for high-stakes decisions.
- **Bias**: test outcomes across user groups; monitor after launch.
- **Transparency**: tell users when they're interacting with AI and what it does with their data.
- **Data use**: whether customer data trains models, where it's processed (residency), supplier terms.
- **Evaluation**: define quality metrics and test sets before launch, measure in production, and keep humans in the loop where needed.
- Frameworks like the **NIST AI Risk Management Framework** and regulations such as the EU AI Act provide structure.

## Data-informed, not data-driven

Data is essential but incomplete: metrics measure what's easy to count, experiments optimise local changes, and some important things (trust, brand, long-term strategy, ethics) don't show up in a two-week A/B test. Combine quantitative data with qualitative research and judgement; be explicit when you decide against the data and why; and watch for optimising a metric at users' expense (engagement that makes people unhappy).

## Common mistakes

- **Collecting data "just in case".**
- **Accessibility as a final audit.**
- **AI features without evaluation** or human oversight.
- **Letting metrics override obvious harm.**
- **Ethics as legal's job alone.**

## Try it

Your team wants to add AI-generated product descriptions for shop owners. List three risks and how you'd handle each.

Possible answer: (1) Wrong or exaggerated claims (for example health claims for food products) → shop owner must review and edit before publishing; prompts and filters avoid medical claims; clear labelling as a draft. (2) Copyright or plagiarism from training data → use a provider with appropriate terms, check outputs for near-copies of existing text. (3) Data handling → don't send customer personal data to the AI provider; check where data is processed and that it isn't used for training without consent. Measure quality: share of drafts accepted with minor edits, complaint rate, time saved.

## Summary

- Build privacy in with data minimisation, clear choices and early work with legal; respect laws such as GDPR and 152-FZ.
- Make products accessible by following WCAG 2.2 in design systems and acceptance criteria; regulations increasingly require it.
- Use AI responsibly with verification, bias testing, transparency, careful data use and evaluation; be data-informed, combining data with research and judgement.

## Key terms

- **Data minimisation:** Collecting only what's needed.
- **WCAG:** Web Content Accessibility Guidelines.
- **Hallucination:** A confident but false AI output.
- **Human in the loop:** Human review of AI decisions.
- **Data-informed:** Using data alongside research and judgement.
