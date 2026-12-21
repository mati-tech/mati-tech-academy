---
title: Data collection and research ethics
module: 3
position: 1
minutes: 30
objectives:
  - Design surveys, interviews and experiments
  - Apply informed consent and data protection
  - Manage research data safely
skills: [research-design-methods]
sources:
  - title: "The Belmont Report"
    url: https://www.hhs.gov/ohrp/regulations-and-policy/belmont-report/index.html
  - title: "ACM Code of Ethics and Professional Conduct"
    url: https://www.acm.org/code-of-ethics
  - title: "GO FAIR: FAIR principles"
    url: https://www.go-fair.org/fair-principles/
---

## Why this matters

Data is only as good as the way it was collected: a leading survey question or a sloppy experiment protocol can't be fixed in analysis. And research involving people carries responsibilities: participants must be protected, their consent respected and their data kept safe. Ethics approval is required for most studies with human participants at universities.

## Surveys

- Use **validated questionnaires** where they exist.
- Write **neutral, single-issue** questions. Bad: "How much do you love our fast new app?" (leading) or "Is the app fast and easy to use?" (double-barrelled).
- Choose response formats deliberately: Likert scales (strongly disagree … strongly agree), multiple choice, open text.
- Keep it short; long surveys get careless answers. Add an **attention check** for online panels.
- **Pilot** with a few people and fix confusing questions.

## Interviews

- **Structured** (fixed questions), **semi-structured** (a guide with follow-ups, most common) or **unstructured**.
- Ask **open** questions ("Tell me about the last time you…"), avoid leading ones, and probe ("What happened next?").
- Record (with consent) and transcribe; take notes on context.

## Experiments

- Write a **protocol**: procedure, materials, instructions, timing, randomisation, measures. Follow it identically for every participant.
- **Blind** where possible: participants (and ideally the person measuring) don't know the condition.
- **Pilot** to catch problems.
- In computing experiments, record versions, hardware, configurations and random seeds (module 4).

## Ethics principles

The **Belmont Report** sets three principles that underlie most research ethics rules:

| Principle | In practice |
|---|---|
| **Respect for persons** | Informed, voluntary consent; the right to withdraw; extra protection for vulnerable people (children, patients) |
| **Beneficence** | Minimise harm and risk; benefits should justify risks |
| **Justice** | Fair selection of participants; burdens and benefits shared fairly |

**Informed consent** tells participants the purpose, what they'll do, risks, how data is used and stored, that participation is voluntary, and how to withdraw. Studies are reviewed by an **ethics committee** (Institutional Review Board, IRB) before starting. **Deception** (hiding the true purpose) needs special justification and a debriefing.

## Data protection

Personal data is regulated: **GDPR** in the EU and, in Russia, **Federal Law 152-FZ** on personal data. Good practice:

- Collect only what you need (**data minimisation**).
- **Pseudonymise** (replace names with codes, keep the key separately) or **anonymise** (irreversibly) as early as possible.
- Store data encrypted, with restricted access, and delete it when no longer needed, as stated in the consent form.
- Be careful with "public" data: scraped social media posts can still identify people.

Write a **data management plan**: what data, formats, storage, backups, access, retention, and what will be shared. Shared data should be **FAIR**: findable, accessible, interoperable and reusable.

## Common mistakes

- **Leading or double-barrelled questions.**
- **No pilot.**
- **Collecting personal data "just in case".**
- **Starting before ethics approval.**
- **Storing identifiable data on personal laptops or public cloud folders.**

## Try it

Rewrite: "Don't you agree that the new library system is faster and more convenient than the old one?"

Possible answer: split it and make it neutral: "How would you rate the speed of the new library system? (1 = very slow, 5 = very fast)" and "How would you rate the convenience of the new library system compared with the old one? (1 = much less convenient, 5 = much more convenient)".

## Summary

- Design surveys with neutral, single-issue questions; run interviews with open questions; follow written experiment protocols; pilot everything.
- Follow respect for persons, beneficence and justice: informed consent, minimal harm, fair participant selection, ethics approval.
- Minimise, pseudonymise and secure personal data under GDPR or 152-FZ, and plan data management to FAIR principles.

## Key terms

- **Informed consent:** Voluntary agreement based on full information about a study.
- **Ethics committee (IRB):** A body that reviews research involving people.
- **Pseudonymisation:** Replacing identifiers with codes, keeping a separate key.
- **Leading question:** A question that suggests an answer.
- **Data management plan:** A document describing how research data is handled.
- **FAIR data:** Findable, accessible, interoperable and reusable data.
