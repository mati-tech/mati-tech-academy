---
title: The structure of a scientific paper
module: 5
position: 1
minutes: 30
objectives:
  - Describe the IMRaD structure
  - Write each section for its purpose
  - Plan a paper with an outline
skills: [scientific-writing-publishing]
sources:
  - title: "Wikipedia: IMRAD"
    url: https://en.wikipedia.org/wiki/IMRAD
  - title: "Simon Peyton Jones: How to write a great research paper"
    url: https://www.microsoft.com/en-us/research/academic-program/write-great-research-paper/
---

## Why this matters

Readers of scientific papers are busy and read selectively: the title, the abstract, a figure, perhaps the conclusion. A standard structure lets them find what they need fast, and lets reviewers check your claims. Knowing what goes where also makes writing much easier.

## IMRaD

Most empirical papers follow **IMRaD**: Introduction, Methods, Results and Discussion, plus a title, abstract, conclusion and references.

| Section | Answers | Contains |
|---|---|---|
| **Title** | What's it about? | Specific, informative, often states the main finding |
| **Abstract** | What's the whole story, briefly? | Context, gap, method, key results with numbers, conclusion (next lesson) |
| **Introduction** | Why does this matter, and what did you do? | Problem and context → what's known → the gap → your question or aim → contributions → paper outline |
| **Related work** (common in CS) | How does this differ from others? | Groups of related approaches and how yours differs |
| **Methods** | How did you do it? | Design, participants or data, materials, procedure, measures, analysis, ethics; enough detail to repeat |
| **Results** | What did you find? | Findings in the order of the questions, with figures, tables and statistics; no interpretation |
| **Discussion** | What does it mean? | Answer to the question, comparison with prior work, explanations, implications, **limitations**, future work |
| **Conclusion** | What should I remember? | Short restatement of contributions and significance |
| **References** | Where is the evidence? | All cited sources in the required style |

Other paper types differ: system papers (design, implementation, evaluation), theory papers (definitions, theorems, proofs), reviews and position papers. Check papers from your target venue.

## The introduction as a funnel

A common shape (Swales' "Create a Research Space"):

1. **Establish the territory**: the topic is important. "Road maintenance costs Russian cities billions of roubles a year…"
2. **Establish the niche**: what's missing. "…but automated detection has been evaluated almost only in daylight."
3. **Occupy the niche**: what you did. "We evaluate three lightweight detectors on 12 000 night-time images and show…"

Then list your **contributions** explicitly, as bullet points if the venue allows: they're what reviewers judge.

## Methods and results

- Methods: write so a competent colleague could **repeat** the study. Use subheadings; cite established methods instead of re-explaining them; follow reporting guidelines for your field.
- Results: report what you found, including **negative or unexpected results**. Lead with the main finding, put numbers in context (effect sizes, CIs), and let figures carry the detail.

## Discussion and limitations

Begin by answering the research question directly. Then relate findings to the literature, explain surprising results, state **practical and theoretical implications**, and be honest about **limitations** (sample, measures, design, generalisability). Good limitations sections increase trust; they don't weaken the paper.

## Planning the paper

Write in an order that suits the thinking, not the reading:

1. Decide the **one key message** and the contributions.
2. Make the **figures and tables** first: they are the evidence.
3. Write **methods and results** (the most concrete parts).
4. Then the **introduction and discussion**.
5. **Abstract and title last.**

Write an **outline** of section headings with one sentence per paragraph before drafting.

## Common mistakes

- **Results mixed with discussion** (unless the venue uses a combined section).
- **Introductions that never state the gap or contributions.**
- **Methods too vague to repeat.**
- **Hiding limitations.**
- **Writing in reading order**, starting with the abstract.

## Try it

Write the three-move introduction (territory, niche, occupation) for a study comparing immediate and delayed feedback in programming exercises, in three sentences.

Possible answer: "Automated feedback is now standard in introductory programming courses and is credited with improving student persistence. However, little is known about whether the timing of feedback matters, as most studies compare feedback with no feedback. We ran a randomised experiment with 120 first-year students comparing feedback within one minute with feedback after 24 hours, and found that immediate feedback increased exercise completion by 17%."

## Summary

- IMRaD organises empirical papers: introduction (why), methods (how), results (what), discussion (meaning).
- Introductions funnel from territory to gap to your contribution; methods allow repetition; discussions answer the question and state limitations.
- Plan with a key message, figures and an outline; write the abstract and title last.

## Key terms

- **IMRaD:** Introduction, Methods, Results and Discussion.
- **Contribution:** A specific new result or artefact a paper offers.
- **Research gap:** What prior work hasn't addressed.
- **Limitations:** Weaknesses that bound the conclusions.
- **Related work:** A section comparing the paper with existing research.
