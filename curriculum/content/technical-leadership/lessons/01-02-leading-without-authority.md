---
title: Leading without authority
module: 1
position: 2
minutes: 30
objectives:
  - Build trust and credibility
  - Influence decisions across teams
  - Handle disagreement constructively
skills: [technical-direction, team-leadership-mentoring]
sources:
  - title: "Tanya Reilly: The Staff Engineer's Path (O'Reilly)"
    url: https://www.oreilly.com/library/view/the-staff-engineers/9781098118723/
  - title: "Harvard Business Review: The Necessary Art of Persuasion (Conger)"
    url: https://hbr.org/1998/05/the-necessary-art-of-persuasion
  - title: "Kim Scott: Radical Candor"
    url: https://www.radicalcandor.com/
---

## Why this matters

Most technical leaders can't order anyone to do anything: the teams they need belong to other managers, the platform is owned by another group, and the product roadmap is decided by product managers. Yet they're expected to get a migration done across ten teams or a security practice adopted company-wide. **Influence** (getting people to want to do something) is the core skill, and it rests on trust.

## Where influence comes from

- **Credibility**: a record of good judgement and delivering what you said, technical depth people respect, admitting mistakes.
- **Relationships**: people help those they know and trust; invest before you need something (helping other teams, reviewing their designs, being reliable).
- **Understanding others' goals**: every team has its own priorities and pressures; proposals that help them reach their goals get adopted.
- **Clarity**: a well-written proposal with evidence and options persuades more than a passionate meeting.
- **Making it easy**: tools, templates, migration scripts and office hours reduce the cost of saying yes.

## A playbook for cross-team change

Suppose you need every team to move from a deprecated logging library to the new observability platform:

1. **Understand the landscape**: who's affected, what it costs them, what they gain; talk to a few teams first.
2. **Write the case**: why now (end of support, incidents, cost), what good looks like, options considered.
3. **Find allies**: an early adopter team, an executive sponsor, platform team support.
4. **Lower the cost**: a migration guide, automated codemods, a shared Slack channel or office hours, a test environment.
5. **Make progress visible**: a dashboard of migrated services; celebrate teams that finish.
6. **Agree deadlines** with the people who own priorities (managers, product), not by announcement.
7. **Escalate rarely and transparently**, with data, as a last resort.

## Disagreement

Disagreement about technical direction is healthy; handled badly, it destroys trust. Good practices:

- **Separate the problem from the person**: argue about options and evidence, not competence.
- **Steelman** the other view: state it so well that its proponent agrees with your summary.
- **Find the real disagreement**: often it's about different goals, assumptions or risk tolerance, not facts. "What would need to be true for your option to be the best one?"
- **Use experiments** when possible: a time-boxed spike or a pilot can settle what arguments can't.
- **Decide how to decide** (lesson 2.2) and then **disagree and commit**: support the decision fully once made, while recording concerns and revisit triggers.
- Kim Scott's **radical candor**: care personally and challenge directly; avoid both ruinous empathy (not saying it) and obnoxious aggression.

## Common mistakes

- **Relying on being right** instead of building support.
- **Asking for help only when you need it.**
- **Proposals that only serve your goals.**
- **Escalating early**, which burns relationships.
- **Re-opening decisions** after committing.

## Try it

You believe your company should adopt a shared API gateway, but three product teams each run their own and see no reason to change. How do you approach it?

Possible answer: interview the teams to understand why they built their own and what pains they have (certificates, rate limiting, auth, on-call); quantify the cost of duplication (incidents, effort, security gaps); write an RFC with options including "keep separate but standardise configuration"; find one team with the biggest pain to pilot the shared gateway with full support; build migration tooling and document benefits from the pilot; agree a timeline with the teams' managers and product leads; keep the door open for teams with genuine special needs; make progress visible and credit the pilot team.

## Summary

- Influence rests on credibility, relationships, understanding others' goals, clear writing and making change easy.
- Drive cross-team change with understanding, a written case, allies, lower costs, visible progress and agreed deadlines; escalate rarely.
- Handle disagreement by separating people from problems, steelmanning, finding the real difference, experimenting, and disagreeing and committing.

## Key terms

- **Influence:** Getting others to want to act, without formal authority.
- **Credibility:** Trust earned through competence and reliability.
- **Steelmanning:** Presenting the strongest version of an opposing view.
- **Disagree and commit:** Fully supporting a decision after voicing disagreement.
- **Radical candor:** Caring personally while challenging directly.
