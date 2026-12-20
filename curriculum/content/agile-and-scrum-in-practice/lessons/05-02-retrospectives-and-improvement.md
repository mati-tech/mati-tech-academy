---
title: Retrospectives and improvement
module: 5
position: 2
minutes: 30
objectives:
  - Plan and run retrospectives with varied formats
  - Turn insights into small experiments
  - Build psychological safety
skills: [scrum-practice, kanban-flow-management]
sources:
  - title: "Esther Derby & Diana Larsen: Agile Retrospectives"
    url: https://pragprog.com/titles/dlret2/agile-retrospectives-second-edition/
  - title: "Retromat: activities for retrospectives"
    url: https://retromat.org/
  - title: "Amy Edmondson (1999): Psychological Safety and Learning Behavior in Work Teams"
    url: https://doi.org/10.2307/2666999
---

## Why this matters

The agile principle "at regular intervals the team reflects on how to become more effective" is what makes teams get better instead of repeating the same problems. Yet retrospectives are often the first meeting cut or turn into the same complaints every time. A well-run retro produces one or two concrete improvements that the team actually tries.

## A five-stage structure

From Derby and Larsen's *Agile Retrospectives*:

1. **Set the stage**: purpose, timebox, a quick check-in ("one word for this sprint").
2. **Gather data**: facts and feelings: timeline of the sprint, metrics (cycle time, bugs, goal met?), what went well and what didn't.
3. **Generate insights**: why did things happen? (5 Whys, fishbone diagrams, grouping themes).
4. **Decide what to do**: pick **one or two** actions with owners; make them small, specific experiments.
5. **Close**: summarise, appreciate each other, quick feedback on the retro itself.

## Formats to keep it fresh

- **Start / Stop / Continue**.
- **Mad / Sad / Glad** (feelings).
- **Sailboat**: wind (what helps), anchors (what slows), rocks (risks), island (goal).
- **4Ls**: Liked, Learned, Lacked, Longed for.
- **Timeline** with emotion curve for longer periods.
- **Data-driven**: review the cumulative flow diagram or cycle time scatterplot and ask what caused outliers.

Retromat.org has hundreds of activities.

## From insight to experiment

Turn "communication is bad" into a testable experiment:

> **Hypothesis**: if we pair on code reviews for 30 minutes after the Daily Scrum, items will wait less in "Review".
> **Action**: try it for one sprint; owner: Oleg reminds the team.
> **Measure**: median time in Review (now 2.5 days).
> **Review**: next retro.

Put the action on the Sprint Backlog so it's visible and gets time. Review last retro's actions first in every retro.

## Psychological safety

Google's Project Aristotle found **psychological safety** (people feel safe to take risks, speak up and admit mistakes without fear of punishment) was the strongest factor in effective teams. Support it:

- The **Prime Directive** (Norm Kerth): "Regardless of what we discover, we understand and truly believe that everyone did the best job they could, given what they knew at the time, their skills and abilities, the resources available, and the situation at hand."
- Focus on systems and processes, not blame.
- Managers usually don't attend unless the team invites them.
- What's said stays in the room unless the team agrees to share it.
- Facilitators model openness ("I made a mistake in planning").

## Beyond the team

Some problems need the wider organisation: take them as impediments with evidence. Run occasional cross-team retros for shared issues and blameless **post-incident reviews** after outages.

## Common mistakes

- **Too many actions**, none done.
- **Same format every time**, leading to boredom.
- **Blame and defensiveness.**
- **Not reviewing previous actions.**

## Try it

Plan a 60-minute retrospective for a team that missed its Sprint Goal because of many unplanned production bugs.

Possible answer: set the stage (5 min, Prime Directive, one-word check-in); gather data (15 min: sprint timeline with each bug marked, count and time spent, goal status); generate insights (20 min: 5 Whys on the top two bug sources, for example missing tests in the payment module); decide (15 min: one experiment such as "every bug fix gets a regression test, and we reserve 20% capacity for unplanned work next sprint", with owners and a measure); close (5 min: appreciations, rate the retro).

## Summary

- Structure retros in five stages; vary formats; use data as well as opinions.
- Choose one or two small, measurable experiments, track them on the Sprint Backlog and review them next time.
- Build psychological safety with the Prime Directive, no blame and confidentiality.

## Key terms

- **Retrospective:** A regular meeting to inspect and improve how the team works.
- **Psychological safety:** Feeling safe to speak up and take risks.
- **Prime Directive:** A statement assuming everyone did their best.
- **5 Whys:** Repeatedly asking why to find root causes.
- **Blameless review:** Analysing problems without blaming individuals.
