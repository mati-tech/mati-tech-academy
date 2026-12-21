---
title: Qualitative analysis and mixed methods
module: 3
position: 3
minutes: 30
objectives:
  - Code and analyse qualitative data thematically
  - Ensure rigour in qualitative research
  - Combine qualitative and quantitative methods
skills: [research-data-analysis]
sources:
  - title: "Braun and Clarke (2006): Using thematic analysis in psychology"
    url: https://doi.org/10.1191/1478088706qp063oa
  - title: "COREQ: reporting qualitative research"
    url: https://www.equator-network.org/reporting-guidelines/coreq/
---

## Why this matters

Numbers tell you **what** and **how much**; interviews, observations and open-ended answers tell you **why** and **how**. Many important questions in software engineering, education and human–computer interaction are qualitative. Qualitative analysis has its own systematic methods; it's not "reading the interviews and picking good quotes".

## Thematic analysis

Braun and Clarke's six phases are the most widely used approach:

1. **Familiarise** yourself with the data: transcribe, read and re-read, note first ideas.
2. **Generate initial codes**: label meaningful segments ("waits for reviewer", "fear of looking incompetent").
3. **Search for themes**: group related codes into candidate themes.
4. **Review themes**: check them against the coded extracts and the whole dataset; split, merge or drop.
5. **Define and name themes**: say what each theme is about and why it matters.
6. **Write up**: tell the analytic story with vivid, representative extracts.

Coding can be **inductive** (codes emerge from the data) or **deductive** (from an existing framework). Tools: NVivo, ATLAS.ti, MAXQDA, Taguette (free), or a spreadsheet.

```python
from collections import Counter, defaultdict

coded_segments = [  # (participant, code) produced by reading interview transcripts
    ("P1", "waits for reviewer"), ("P1", "fear of judgement"), ("P2", "waits for reviewer"),
    ("P2", "learns from feedback"), ("P3", "fear of judgement"), ("P3", "nitpicking comments"),
    ("P4", "learns from feedback"), ("P4", "waits for reviewer"), ("P5", "nitpicking comments"),
    ("P5", "fear of judgement"), ("P6", "learns from feedback"), ("P6", "tool friction"),
]
themes = {
    "Review as a bottleneck": ["waits for reviewer", "tool friction"],
    "Social risk": ["fear of judgement", "nitpicking comments"],
    "Review as learning": ["learns from feedback"],
}
participants_per_code = defaultdict(set)
for p, code in coded_segments:
    participants_per_code[code].add(p)

for theme, codes in themes.items():
    people = set().union(*(participants_per_code[c] for c in codes))
    print(f"{theme:24} {len(people)}/6 participants  codes: {', '.join(codes)}")
print("most frequent codes:", Counter(c for _, c in coded_segments).most_common(2))
```

```text
Review as a bottleneck   4/6 participants  codes: waits for reviewer, tool friction
Social risk              3/6 participants  codes: fear of judgement, nitpicking comments
Review as learning       3/6 participants  codes: learns from feedback
most frequent codes: [('waits for reviewer', 3), ('fear of judgement', 3)]
```

Counting helps show how widespread a theme is ("five of six participants…"), but in qualitative research a theme's importance comes from its meaning for the question, not only its frequency.

## Rigour in qualitative research

Instead of reliability and validity, qualitative researchers talk about **trustworthiness**:

- **Credibility**: member checking (asking participants if interpretations ring true), triangulation across data sources, prolonged engagement.
- **Transferability**: rich description of context so readers can judge where findings apply.
- **Dependability**: an audit trail of decisions, a codebook, and sometimes two coders comparing their coding (inter-coder agreement).
- **Confirmability**: reflexivity, being explicit about the researcher's own position and possible biases.

Use reporting checklists such as **COREQ** for interviews and focus groups.

## Mixed methods

Combining approaches gives both breadth and depth:

| Design | Sequence | Example |
|---|---|---|
| **Explanatory sequential** | Quantitative, then qualitative to explain | A/B test shows a drop in sign-ups; interviews find out why |
| **Exploratory sequential** | Qualitative, then quantitative to test | Interviews reveal reasons; a survey measures how common they are |
| **Convergent** | Both at once, compared | Usage logs and interviews collected in parallel and integrated |

The key is **integration**: explicitly connecting the strands in the analysis and discussion, not just reporting two separate studies.

## Common mistakes

- **Cherry-picking quotes** that support a prior opinion.
- **Themes that are just topics** ("Code review") rather than patterns of meaning ("Review is experienced as a social risk").
- **No audit trail** of how codes and themes were developed.
- **Claiming statistical generalisation** from 10 interviews.
- **Mixed methods without integration.**

## Try it

You have open-ended answers from 200 students about why they skip lectures. Describe how you'd analyse them and how you could follow up quantitatively.

Possible answer: thematic analysis: read all answers, code them inductively (for example "recordings available", "clashes with work", "lecture pace"), group codes into themes, check with a second coder on a subset, and report themes with representative quotes and counts. Follow up with an exploratory sequential design: a survey measuring how common each reason is across all students, and whether reasons differ by year or job status.

## Summary

- Thematic analysis moves systematically from familiarisation and coding to reviewed, defined themes.
- Qualitative rigour means trustworthiness: credibility, transferability, dependability and confirmability.
- Mixed-methods designs combine quantitative and qualitative strands sequentially or in parallel, with explicit integration.

## Key terms

- **Code:** A label for a meaningful segment of qualitative data.
- **Theme:** A pattern of shared meaning across the data.
- **Thematic analysis:** A method for identifying and interpreting themes.
- **Reflexivity:** Reflecting on how the researcher influences the research.
- **Member checking:** Asking participants to review interpretations.
- **Mixed methods:** Research combining quantitative and qualitative approaches.
