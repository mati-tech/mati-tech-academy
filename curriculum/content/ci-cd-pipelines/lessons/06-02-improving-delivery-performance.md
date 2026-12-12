---
title: Improving delivery performance
module: 6
position: 2
minutes: 25
objectives:
  - Map the path from idea to production and find bottlenecks
  - Apply practices that DORA research links to better delivery
  - Build a culture of small, safe, frequent changes
skills: [continuous-delivery]
sources:
  - title: "DORA: Capabilities catalog"
    url: https://dora.dev/capabilities/
  - title: "Nicole Forsgren, Jez Humble, Gene Kim: Accelerate"
    url: https://itrevolution.com/product/accelerate/
  - title: "Google Cloud: State of DevOps reports"
    url: https://dora.dev/research/
---

## Why this matters

Buying a CI tool doesn't make delivery fast. Many teams have pipelines that run in 8 minutes but still take three weeks to get a change to users: waiting for reviews, a weekly change board, a manual test phase, a release train. Improving delivery means finding where work **waits** and removing that, technically and organisationally.

## Map the value stream

Follow a typical change from "ready to start" to "in production" and measure each stage:

```text
idea ready ─► coding ─► PR open ─► review ─► merged ─► CI ─► staging ─► approval ─► production
             2 days     ─         3 days    ─         12 min  1 day    5 days       10 min
```

Here the code takes 2 days to write but over 9 days to reach users, mostly **waiting** for review and approval. Improving the pipeline speed (12 minutes) would change almost nothing; faster reviews and replacing the weekly approval with automated checks would.

## Practices that make a difference

DORA's research links these capabilities to better delivery and organisational performance:

**Technical**
- Version control for everything (code, config, infrastructure, pipelines).
- Trunk-based development with small batches.
- Test automation that developers trust; fast feedback.
- Deployment automation and continuous delivery.
- Loosely coupled architecture: teams can deploy independently (see the System Design course).
- Monitoring, observability and proactive failure notification.
- Security built into the pipeline ("shift left").
- Database change management (lesson 4.3).

**Process and culture**
- Small pull requests and quick reviews (a target like "reviewed within 4 hours"); pair or mob programming as an alternative to slow asynchronous review.
- Lightweight change approval: peer review plus automated checks, instead of distant change advisory boards, which research found don't reduce failures but do slow delivery.
- Blameless postmortems and learning from incidents.
- A generative culture where information flows and problems are raised early.
- Teams with the autonomy to change their tools and process.

## Making changes small

Most improvements come back to **batch size**:

- Split features into thin vertical slices that each reach production (behind flags if incomplete).
- Merge at least daily; aim for pull requests a reviewer can understand in under 30 minutes.
- Separate refactoring from behaviour changes.
- Deploy each merge (or several times a day), not weekly.

## An improvement loop

1. Measure DORA metrics and the value stream (lesson 5.3).
2. Pick the **biggest constraint** (where work waits longest or fails most).
3. Try one change for a few weeks (for example "review within 4 hours", "automate the staging approval with smoke tests").
4. Measure again; keep what works.
5. Repeat. Improvement is continuous, not a project.

## Common mistakes

- **Optimising the pipeline** when the real delay is human waiting time.
- **Big pull requests** that sit in review for days.
- **Heavy approval boards** replacing automated checks.
- **Using metrics to blame** instead of to learn.

## Try it

1. A team's lead time is 3 weeks: coding 3 days, review 6 days, QA phase 5 days, release train every 2 weeks. Suggest three changes.
2. Why do smaller pull requests usually get reviewed faster and more thoroughly?

Possible answers: 1. Smaller PRs with a team agreement to review within a day (or pair programming); move testing into the pipeline (automated tests written with the feature, testers working with developers before merge) to replace the separate QA phase; deploy every merge to production behind feature flags instead of a two-week release train. 2. They take less time to understand, so reviewers start them sooner and can actually reason about every line; risk per change is lower and feedback is quicker, so authors fix issues while context is fresh.

## Summary

- Map the value stream: most lead time is usually waiting, not pipeline time.
- Technical practices (trunk-based, automation, loose coupling, monitoring) and cultural ones (fast reviews, lightweight approval, blameless learning) both matter.
- Reduce batch size everywhere.
- Improve continuously: measure, fix the biggest constraint, measure again.

## Key terms

- **Value stream map:** A view of all steps and waits from idea to production.
- **Batch size:** The amount of change delivered at once.
- **Change advisory board:** A group approving changes; slow when used for every change.
- **Constraint (bottleneck):** The stage that limits overall flow.
- **Generative culture:** A culture of high cooperation and information flow.
