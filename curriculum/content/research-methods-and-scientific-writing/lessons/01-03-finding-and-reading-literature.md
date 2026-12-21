---
title: Finding and reading literature
module: 1
position: 3
minutes: 30
objectives:
  - Search databases effectively
  - Read papers efficiently and critically
  - Synthesise sources in a literature review
skills: [research-design-methods, scientific-writing-publishing]
sources:
  - title: "Google Scholar search tips"
    url: https://scholar.google.com/intl/en/scholar/help.html
  - title: "Keshav: How to read a paper"
    url: https://doi.org/10.1145/1273445.1273458
  - title: "PRISMA statement for systematic reviews"
    url: https://www.prisma-statement.org/
---

## Why this matters

Before designing a study, you need to know what's already known, which methods others used, and where the gap is. Researchers read far more than they write. Searching and reading efficiently, and judging what you read, saves you from repeating old work or trusting weak papers.

## Where to search

| Source | Good for |
|---|---|
| **Google Scholar** | Broad coverage, citation counts, "cited by" links |
| **Semantic Scholar**, **OpenAlex** | Free, AI-assisted search and citation graphs |
| **arXiv** | Preprints in CS, physics, maths (not yet peer-reviewed) |
| **IEEE Xplore**, **ACM Digital Library** | Computing and engineering |
| **PubMed** | Medicine and life sciences |
| **Scopus**, **Web of Science** | Curated, subscription databases (often via a university) |
| **eLibrary.ru**, **CyberLeninka** | Russian-language research |

## Searching well

- List **keywords and synonyms** ("pothole", "road damage", "pavement distress").
- Combine them with **Boolean operators**: `("pothole" OR "road damage") AND (detection OR segmentation) AND (night OR "low light")`.
- Use **phrases in quotes** and filters (year, field).
- **Snowball**: check the references of a good paper (backward) and the papers citing it (forward).
- Start with a recent **survey or review paper** to map the field.
- Record searches (where, when, terms) so you can repeat them; for **systematic reviews** this is required (PRISMA).

## Reading efficiently: the three-pass method

S. Keshav's approach:

1. **First pass (5–10 minutes)**: title, abstract, introduction, headings, conclusions, figures. Decide: relevant? What kind of paper? Main claim?
2. **Second pass (about an hour)**: read fully but skip proofs and details; note key points, methods, results and questions.
3. **Third pass (hours)**: for papers central to your work, reconstruct the reasoning and look for hidden assumptions and weaknesses.

Most papers only deserve the first pass.

## Reading critically

Ask of every paper:

- Is the **question** clear and the **claim** precise?
- Does the **design** fit the claim (for example, causal claims from a randomised experiment)?
- Are the **sample**, data and baselines adequate? Is variability reported?
- Do the **conclusions** follow from the results, or go further?
- Who funded it, and could that bias it? Is the venue reputable? Is it peer-reviewed or a preprint?

## Synthesising: writing a literature review

A literature review is **not** a list of summaries ("Smith did X. Lee did Y."). It's organised by **themes or approaches**, comparing and connecting sources, and ends by showing the **gap** your work fills. A **synthesis matrix** helps: rows are papers, columns are your themes (method, dataset, result, limitation).

| Paper | Method | Data | Night results? | Limitation |
|---|---|---|---|---|
| A (2023) | YOLOv8 | 5k daytime images | No | Day only |
| B (2024) | U-Net segmentation | Mixed | Yes, drop of 20% | One city |
| C (2025) | Thermal camera | Night | Yes | Expensive hardware |

From the matrix: "Existing work rarely evaluates low-cost RGB cameras at night (A, B), while night-focused work relies on expensive sensors (C)." That sentence is your gap.

Use a **reference manager** (Zotero, Mendeley, JabRef) from day one to store papers, notes and citations.

## Common mistakes

- **Relying on one database** or the first page of results.
- **Citing papers you haven't read**, or from their abstracts only.
- **Treating preprints as established fact.**
- **Summary-by-summary reviews** with no synthesis.
- **Stopping too early**, then discovering a near-identical study.

## Try it

Write a Boolean search query for studies on how code review affects software defects, and name two databases to run it in.

Possible answer: `("code review" OR "peer review" OR "code inspection") AND (defect* OR bug* OR "software quality")`, in the ACM Digital Library and IEEE Xplore, then Google Scholar for snowballing.

## Summary

- Search several databases with synonyms, Boolean operators and snowballing, and record your searches.
- Read in passes, and judge each paper's question, design, data and conclusions critically.
- Synthesise by themes with a matrix to reveal the gap, and use a reference manager.

## Key terms

- **Literature review:** A synthesis of existing research on a topic.
- **Snowballing:** Following references and citations from key papers.
- **Preprint:** A paper shared before peer review.
- **Systematic review:** A review following a predefined, reproducible search and selection protocol.
- **Synthesis matrix:** A table comparing sources across themes.
- **Research gap:** What existing work hasn't answered.
