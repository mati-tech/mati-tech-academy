---
title: "Capstone: your engineering communication portfolio"
kind: capstone
submit: [link, text]
points: 100
minutes: 600
---

## The brief

Build a **communication portfolio** around one technical project: something you've built for another course, a university or work project, or a small open-source contribution. The portfolio shows the kinds of writing and speaking this course covered, all about the same project, so a reader (a teacher, a future employer, a teammate) can see how you'd communicate in a real team.

If you don't have a project yet, build a small one first. A simple tool from another Academy course is enough: a Python script, a web page, a database with queries, a C program. The project doesn't need to be impressive; the communication does.

Put everything in one public GitHub repository (or a public folder with a GitHub repository for the code), so the portfolio is easy to share on your CV.

## Requirements

Your portfolio must contain these seven pieces. You may reuse work from the course's practice tasks if it's about the same project, but improve it using the feedback you received.

1. **README** for the project: what it does, who it's for, how to install and run it (commands someone can copy), an example, how to get help, and the project's status. A reader who has never seen the project should be able to run it in 10 minutes.
2. **A pull request** with a proper description: what changed, why, how it was tested, and anything reviewers should look at closely. Include **at least three review comments**: get a classmate or colleague to review it (or review someone else's PR and include your comments). Show at least one reply where you respond to feedback.
3. **Two tickets:** one **bug report** (steps to reproduce, expected and actual results, environment) and one **feature request** written as a user story with at least three Given/When/Then acceptance criteria. They can be GitHub issues in your repository.
4. **A mini design doc** (400–800 words) for a change or feature you'd like to make, with goals, non-goals, the design, at least two alternatives, and cross-cutting concerns. Plus **one ADR** for a decision you've already made in the project (for example, the language, database or hosting you chose).
5. **A non-technical explanation** (200–350 words) of the project or of the change in your design doc, written for a manager, client or user who isn't technical. Lead with the impact; give options with a recommendation if there's a decision to make. Include a short note on how a non-technical reader understood it.
6. **A 5-minute recorded demo** (4–6 minutes) of the project, with a one-sentence message and the structure problem, what you did, proof, what's next.
7. **A blameless postmortem** of something that went wrong during the project: a bug that reached a user, lost work, a deadline you missed, a deployment that failed. Real is best; a realistic invented one is acceptable if you say so. Include a timeline, causes in terms of systems and processes, lessons (including where you got lucky), and at least three specific action items with owners and dates.

Also include a short **index** (a `PORTFOLIO.md` file, or a section in the README) that links to every piece.

## What to hand in

- The link to your public repository, with `PORTFOLIO.md` linking to all seven pieces (pull request, issues and the demo video can be links).
- A short reflection (8–12 sentences): which piece was hardest to write and why; one piece of feedback that changed your work; one communication habit you'll keep in your next team.

Before publishing, check that nothing in the portfolio contains passwords, private keys, real customers' personal data or confidential information from an employer.

## How it's graded

| Criterion | Points |
| --- | --- |
| README: a newcomer can understand and run the project; clear, plain writing | 15 |
| Pull request: complete description, real review comments, and a constructive reply to feedback | 15 |
| Bug report and user story: reproducible steps; testable acceptance criteria | 10 |
| Design doc and ADR: clear goals and non-goals, fair alternatives, honest consequences | 15 |
| Non-technical explanation: impact first, no unexplained jargon, numbers in context, reader test | 10 |
| Recorded demo: one clear message, good structure, prepared and narrated, within time | 15 |
| Blameless postmortem: timeline, system causes, lessons including luck, specific action items | 15 |
| Index, reflection and overall quality (consistent, proofread, nothing private exposed) | 5 |

## Hints

- Work on one piece at a time and commit after each, with a clear commit message. The commit history is part of how you communicate too.
- Read each piece aloud before you finish it. Sentences that are hard to say are usually hard to read.
- Ask a different person to review each piece if you can: a programmer for the PR, a non-technical friend for the explanation.
- Use the checklists from the lessons: the bug report template (lesson 2.2), the review comment labels (3.1), the four-part talk structure (4.2), the postmortem sections (5.2).
- Link the portfolio from your CV. Many employers can't see your code from a former job, but they can see how you write.
