---
title: Threat model a school club website
kind: homework
submit: [file, text]
points: 15
minutes: 60
---

## Task

A school's chess club wants a small website. Members log in to see the tournament calendar, sign up for tournaments and pay a small entry fee through an external payment provider. The club leader can add tournaments, see who signed up and email all members. Member data (name, email, class, phone number of a parent) is stored in a database.

1. **What are we working on?** Draw a data flow diagram: external entities, processes, data stores, data flows and trust boundaries.
2. **Assets:** list the assets that need protecting, and which CIA property matters most for each.
3. **What can go wrong?** Use STRIDE to find at least **two threats per category** (12 or more in total). Say which element or data flow each affects.
4. **Prioritise:** score each threat with likelihood × impact (1–5 each) and sort them.
5. **What are we going to do about it?** For the top five, choose a treatment and a concrete mitigation.
6. **Did we do a good enough job?** Name one part of the system your model covers least well, and what you'd ask the club to find out.

## What to hand in

Your diagram (image or photo), the asset list, the threat table with scores, the mitigations and your answer to question 6.

## How it's graded

| Criterion | Points |
| --- | --- |
| Clear DFD with all element types and trust boundaries | 4 |
| Assets with the right CIA property | 2 |
| At least 12 realistic STRIDE threats linked to elements | 4 |
| Sensible scores and mitigations for the top five | 4 |
| Honest review of the model's gaps | 1 |
