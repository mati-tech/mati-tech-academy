---
title: Hiring and interviewing
module: 5
position: 1
minutes: 35
objectives:
  - Design a fair interview process
  - Assess skills with structured interviews
  - Reduce bias in hiring decisions
skills: [engineering-delivery-leadership, team-leadership-mentoring]
sources:
  - title: "Google re:Work: Use structured interviewing"
    url: https://rework.withgoogle.com/en/guides/hiring-use-structured-interviewing
  - title: "Schmidt and Hunter (1998): The validity and utility of selection methods (Psychological Bulletin)"
    url: https://psycnet.apa.org/record/1998-10661-006
  - title: "Gergely Orosz: Hiring software engineers (The Pragmatic Engineer)"
    url: https://blog.pragmaticengineer.com/
---

## Why this matters

Every hire changes the team for years; a bad hire costs months of lost productivity and morale, and a missed great candidate is invisible but just as costly. Technical leaders design interviews, conduct them and make recommendations. Unstructured "let's chat and see" interviews predict job performance poorly and let bias decide; research on selection methods consistently finds **structured interviews** and **work-sample tests** among the better predictors.

## Designing the process

1. **Define the role**: the outcomes the person will deliver in the first year, and the competencies needed (for example system design, coding quality, debugging, collaboration, communication, ownership), with what "good" looks like at the level.
2. **Map each competency to one interview** so nothing is assessed twice by accident and nothing is missed.
3. **Use realistic tasks**: a practical coding exercise similar to the work (pairing on a small feature or a bug fix), a system design discussion based on a real problem, a review of code with deliberate issues; avoid puzzle questions unrelated to the job.
4. **Prepare questions and scoring rubrics** in advance: behavioural questions ("Tell me about a time you disagreed with a technical decision. What did you do?") with descriptions of weak, adequate and strong answers.
5. **Respect candidates' time**: limited take-home work (2–3 hours at most, or paid), clear schedule and quick feedback.

## Scoring and deciding

Each interviewer scores independently against the rubric **before** discussing with others (to avoid anchoring on the loudest voice), with written evidence. Calibration over time shows whether interviewers score consistently:

```python
import statistics as st

scores = {  # interviewer: scores (1-4) given across the last 12 candidates for the same competency
    "Anna": [3, 2, 3, 4, 2, 3, 3, 2, 3, 4, 3, 2],
    "Boris": [4, 4, 4, 4, 3, 4, 4, 4, 4, 4, 3, 4],
    "Chen": [2, 1, 2, 3, 1, 2, 2, 1, 2, 3, 2, 1],
    "Dina": [3, 2, 3, 3, 2, 3, 2, 2, 3, 4, 3, 2],
}
team_mean = st.mean(s for v in scores.values() for s in v)
for name, s in scores.items():
    m, spread = st.mean(s), st.pstdev(s)
    note = []
    if m - team_mean > 0.6: note.append("consistently generous")
    if team_mean - m > 0.6: note.append("consistently harsh")
    if spread < 0.45: note.append("little discrimination between candidates")
    print(f"{name:6} mean {m:.2f}  spread {spread:.2f}  {', '.join(note) or 'in line with the panel'}")
print(f"panel mean {team_mean:.2f}")
```

```text
Anna   mean 2.83  spread 0.69  in line with the panel
Boris  mean 3.83  spread 0.37  consistently generous, little discrimination between candidates
Chen   mean 1.83  spread 0.69  consistently harsh
Dina   mean 2.67  spread 0.62  in line with the panel
panel mean 2.79
```

Boris rates almost everyone 4 (his scores say little), Chen rates everyone low; both distort decisions. Calibration sessions (scoring the same recorded or written answers together) and rubric examples fix this. Make the decision against the role's bar, not by comparing candidates to whoever interviewed last week, and record reasons.

## Reducing bias

- Structured questions and rubrics for everyone.
- Diverse interview panels and trained interviewers.
- Independent scoring before discussion.
- Judge **evidence** against competencies, not "culture fit" (which often means "like us"); consider "culture add" instead.
- Review the pipeline for drop-offs by group and fix the stages where they happen.
- Comply with employment law (no questions about age, family plans, religion, health, nationality beyond legal work authorisation).

## Common mistakes

- **Unstructured chats** and gut-feeling decisions.
- **Algorithm puzzles** unrelated to the work.
- **Interviewers who don't know what they're assessing.**
- **Group discussion before independent scores.**
- **Slow processes** that lose good candidates.

## Try it

Design a four-stage interview process for a senior backend engineer.

Possible answer: (1) 30-minute recruiter/hiring manager call: motivation, role fit, logistics; (2) 90-minute practical coding session pairing on a realistic task (add an endpoint with validation and tests to a small existing service), rubric covering correctness, code quality, testing, communication; (3) 60-minute system design discussion on a problem the team really faced (for example designing a rate-limited notification service), rubric covering requirements, trade-offs, scalability, reliability; (4) 60-minute behavioural interview on collaboration, ownership, mentoring and handling disagreement, with structured questions and rubric. Independent scoring, a debrief within 48 hours, a decision against the senior bar and feedback to the candidate within a week.

## Summary

- Define role outcomes and competencies, map them to interviews, and use realistic tasks with prepared questions and rubrics.
- Score independently with evidence, calibrate interviewers, and decide against the bar.
- Reduce bias with structure, diverse trained panels, evidence-based judgement, pipeline review and legal compliance.

## Key terms

- **Structured interview:** Same questions and scoring criteria for all candidates.
- **Rubric:** A description of what weak, adequate and strong answers look like.
- **Work sample:** A task resembling the actual job.
- **Calibration:** Aligning interviewers' scoring standards.
- **Hiring bar:** The standard a candidate must meet for the role and level.
