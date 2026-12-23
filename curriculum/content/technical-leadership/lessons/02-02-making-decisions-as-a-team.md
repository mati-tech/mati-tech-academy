---
title: Making decisions as a team
module: 2
position: 2
minutes: 30
objectives:
  - Use RFCs and design reviews
  - Choose decision-making methods
  - Disagree and commit
skills: [technical-direction, team-leadership-mentoring]
sources:
  - title: "Gergely Orosz: Software engineering RFC and design doc examples"
    url: https://blog.pragmaticengineer.com/rfcs-and-design-docs/
  - title: "RACI and DACI decision frameworks (Atlassian Team Playbook)"
    url: https://www.atlassian.com/team-playbook/plays/daci
  - title: "IETF: RFC 7282, On consensus and humming in the IETF"
    url: https://www.rfc-editor.org/rfc/rfc7282
---

## Why this matters

Teams waste enormous energy on decisions: endless debates, decisions made by whoever argues longest, decisions quietly reversed, or decisions nobody remembers. A technical leader doesn't need to make every decision; they need to make sure decisions get made **well, at the right level, at the right speed**, with people feeling heard. Clear methods turn arguments into progress.

## Written proposals: RFCs and design docs

For significant changes (new services, major refactors, cross-team interfaces, new technologies), write an **RFC** (request for comments) or design doc before building:

```text
Title: Move background jobs from cron scripts to a job queue
Author / date / status: draft → in review → accepted / rejected
Context and problem: what's wrong today, with evidence (failures, incidents, effort)
Goals and non-goals: what this will and won't address
Proposal: the design, with a diagram; how it works; migration plan
Alternatives considered: and why they weren't chosen
Risks and open questions: what could go wrong; what we don't know yet
Rollout and measurement: phases, how we'll know it worked
```

Share it with a clear **review deadline** and named reviewers (including people who'll disagree), collect comments in the document, hold a short meeting only for unresolved points, and record the outcome (an ADR for architecture decisions). Writing forces clarity, includes people who think better asynchronously or in another time zone, and leaves a record.

## How to decide

Not everything needs consensus. Match the method to the decision:

| Method | When | Risk |
|---|---|---|
| **Individual decides** (the owner, after consulting) | Two-way doors, the owner's area, urgent incidents | Others feel excluded if not consulted |
| **Consultative / advice process** | Most significant decisions: owner decides after seeking input from affected people and experts | Needs a clear owner |
| **Consensus** (no strong objection; "rough consensus" as in the IETF) | Team norms, working agreements, things everyone must live with daily | Slow; can water decisions down |
| **Vote** | Rarely; tie-breaking between equally good options | Creates winners and losers |
| **Escalate** | Cross-team conflicts the teams can't resolve, or decisions above the team's authority | Overuse undermines autonomy |

Frameworks such as **DACI** (Driver, Approver, Contributors, Informed) make roles explicit before the discussion starts. Two good habits: state at the start **who decides and how**, and set a **deadline**; a reasonable decision on time usually beats a perfect decision too late.

## Disagree and commit, revisited

When the decision goes against your view (or against a team member's), commit fully: implement it well, don't undermine it, and record the concerns and conditions for revisiting. As a leader, model this visibly. If new evidence appears, raise it through the agreed process rather than relitigating informally.

## Common mistakes

- **No owner**, so discussions loop.
- **Consensus for everything**, so decisions stall.
- **Leader decides everything**, so the team stops thinking.
- **Decisions in hallways** that others never hear about.
- **RFCs as approval theatre** after the work is already done.

## Try it

Your team has argued for three weeks about whether to adopt TypeScript for an existing JavaScript front end. How do you get to a decision?

Possible answer: name an owner (the tech lead or the front-end lead) and a decision method (advice process: owner decides after input) with a deadline (one week); ask a proponent to write a short RFC covering problems with the current code (bugs, refactoring fear), the proposal (incremental adoption with `allowJs`, strict mode for new files), costs (learning, build changes), alternatives (JSDoc types, more tests) and a trial plan; collect written comments; hold a 30-minute meeting on open points; decide, possibly as a time-boxed experiment on one module with success criteria; record it as an ADR; ask everyone to commit, and revisit after the trial.

## Summary

- Use RFCs/design docs for significant changes: context, goals and non-goals, proposal, alternatives, risks, rollout; review with deadlines and named reviewers.
- Match the decision method to the decision (individual, advice process, consensus, vote, escalation), and say who decides, how and by when.
- Disagree and commit, model it as a leader, and revisit through the process when evidence changes.

## Key terms

- **RFC / design doc:** A written proposal circulated for feedback.
- **Advice process:** The owner decides after consulting affected people and experts.
- **Rough consensus:** Agreement without strong unresolved objections.
- **DACI:** Driver, Approver, Contributors, Informed.
- **Non-goals:** What a proposal deliberately doesn't address.
