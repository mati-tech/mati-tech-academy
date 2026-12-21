---
title: Writing clearly
module: 5
position: 2
minutes: 30
objectives:
  - Write precise, concise scientific prose
  - Write an abstract and title
  - Design effective figures and tables
skills: [scientific-writing-publishing]
sources:
  - title: "Gopen and Swan (1990): The science of scientific writing"
    url: https://www.americanscientist.org/blog/the-long-view/the-science-of-scientific-writing
  - title: "Rougier et al. (2014): Ten simple rules for better figures"
    url: https://doi.org/10.1371/journal.pcbi.1003833
  - title: "Mensh and Kording (2017): Ten simple rules for structuring papers"
    url: https://doi.org/10.1371/journal.pcbi.1005619
---

## Why this matters

Good research written badly is ignored or misunderstood; reviewers reject papers they can't follow. Clear writing isn't decoration. It's how you make readers understand and believe your work, often in a language that isn't their first (or yours).

## Principles of clear scientific prose

- **One idea per paragraph**, introduced by its first (topic) sentence.
- **Old before new**: start sentences with familiar information and end with the new, important part, where readers expect emphasis (Gopen and Swan).
- **Keep subject and verb close**: "The model, which was trained on 12 000 images collected over six months from three cities, achieved…" is harder than "We trained the model on 12 000 images… It achieved…".
- **Prefer concrete and precise words**: "reduced latency from 120 to 80 ms" rather than "significantly improved performance". Use "significant" only for statistical significance.
- **Cut filler**: "It is important to note that", "in order to" → "to", "a large number of" → "many".
- **Active voice is usually clearer** ("We measured…"), and is accepted by most journals; passive is fine when the actor doesn't matter.
- **Define terms and abbreviations** at first use, and use them consistently. Don't switch between "accuracy", "performance" and "quality" for the same thing.
- **Hedge appropriately**: "suggests", "is associated with" for observational results; don't overclaim or bury findings in qualifiers.

Before: "It can be seen from the results that there was a significant improvement in the performance of the proposed approach in comparison to the baseline methods."

After: "Our method reduced error by 18% compared with the strongest baseline (Table 2)."

## Titles and abstracts

A good **title** is specific and searchable: "Lightweight CNNs detect potholes at night with 81% recall on low-cost dashcams" beats "A novel approach to road damage detection".

A structured **abstract** (150–250 words), even if not labelled, covers:

1. **Context** (1–2 sentences): why the problem matters.
2. **Gap or aim** (1 sentence).
3. **Methods** (1–2 sentences): design, data, sample.
4. **Results** (2–3 sentences): the main findings **with numbers**.
5. **Conclusion** (1 sentence): implication.

Many readers will only read the abstract, so it must stand alone: no undefined abbreviations or citations.

## Figures and tables

- Each figure should make **one point**; say it in the caption ("Night-time recall drops for all models, most for YOLO-n").
- Captions should be **self-contained**: what is shown, units, sample size, what error bars mean.
- Show **uncertainty**: error bars, CIs or individual data points.
- Choose the chart for the comparison (bars for categories, lines for trends, scatter for relationships, box or violin plots for distributions).
- Label axes with **units**, use readable font sizes, and colour-blind-friendly palettes; don't rely on colour alone.
- Use **tables** for precise values readers will look up; bold the best result and explain what bold means.
- Refer to every figure and table in the text.

## Revising

Draft fast, then revise in passes: structure (does each section do its job?), paragraphs, sentences, then proofreading. Read aloud, ask a colleague who doesn't know the work, and leave a draft overnight before revising. Grammar tools and AI assistants can help with language, but check that they don't change meaning, and follow your venue's AI policy (lesson 5.3).

## Common mistakes

- **Long, abstract sentences** with nominalisations ("the performance of an evaluation of").
- **Inconsistent terms** for the same thing.
- **Figures without units, error bars or a clear message.**
- **Abstracts without numbers.**
- **"Significant" used loosely.**

## Try it

Rewrite: "In this paper, a study is presented in which an investigation was carried out into the effects of feedback timing on students, and the results obtained show that a considerable improvement was observed."

Possible answer: "We studied how feedback timing affects programming students. Students who received feedback within one minute completed 17% more exercises than those who waited 24 hours (95% CI 7–27%)."

## Summary

- Write one idea per paragraph, old information before new, subjects near verbs, and precise, concrete words.
- Make titles specific and abstracts structured, self-contained and quantitative.
- Design each figure to make one point, with self-contained captions, units and uncertainty; revise in passes.

## Key terms

- **Topic sentence:** The first sentence of a paragraph, stating its point.
- **Structured abstract:** An abstract covering context, aim, methods, results and conclusion.
- **Nominalisation:** Turning verbs into nouns ("performed an analysis" instead of "analysed").
- **Hedging:** Language expressing appropriate uncertainty.
- **Self-contained caption:** A caption understandable without the main text.
