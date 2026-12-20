---
title: Refinement and prioritisation
module: 3
position: 2
minutes: 30
objectives:
  - Refine the backlog continuously
  - Prioritise with value, cost of delay, MoSCoW and WSJF
  - Map stories with story mapping
skills: [agile-planning-forecasting]
sources:
  - title: "The Scrum Guide (2020): Product Backlog"
    url: https://scrumguides.org/scrum-guide.html#product-backlog
  - title: "Jeff Patton: User Story Mapping"
    url: https://jpattonassociates.com/story-mapping/
  - title: "Scaled Agile: Weighted Shortest Job First (WSJF)"
    url: https://framework.scaledagile.com/wsjf
---

## Why this matters

The Product Backlog is never finished: new ideas, feedback and problems arrive every week. Without regular refinement, Sprint Planning turns into hours of confusion; without clear prioritisation, the loudest stakeholder wins. A well-kept backlog lets the team always work on the most valuable thing next.

## Refinement

**Backlog refinement** is the ongoing act of breaking down and adding detail (description, acceptance criteria, size, order) to items. The Product Owner leads; Developers help clarify and estimate. Good practice:

- Refine items 1–2 sprints ahead so the top of the backlog is **ready** (understood, small, testable).
- Keep the backlog **DEEP**: **D**etailed appropriately (top items detailed, far items rough), **E**stimated, **E**mergent, **P**rioritised.
- Remove items nobody will do (an endless backlog is a wish list, not a plan).
- Some teams use a **Definition of Ready**; keep it light so it doesn't become a gate.

## Prioritising

Order by value, risk, cost, dependencies and learning. Techniques:

- **MoSCoW**: Must have, Should have, Could have, Won't have (this time). Simple for release scope; beware everything becoming "Must".
- **Value vs effort** matrix: quick wins first (high value, low effort).
- **Cost of Delay**: how much value is lost per week of waiting (regulatory deadlines, seasonal sales, competitor moves).
- **WSJF** (Weighted Shortest Job First, from Reinertsen, popular in SAFe): Cost of Delay ÷ job size; do short, urgent, valuable work first.
- **Kano model**: basic expectations vs performance features vs delighters.
- **Risk-first**: tackle risky items early to learn and fail cheaply.

```python
# WSJF: cost of delay = business value + time criticality + risk reduction (relative 1-10 scores)
items = [
    {"item": "Card payments",         "value": 8, "time": 6,  "risk": 3, "size": 8},
    {"item": "Holiday opening hours", "value": 3, "time": 10, "risk": 1, "size": 1},
    {"item": "Loyalty programme",     "value": 7, "time": 2,  "risk": 2, "size": 13},
    {"item": "Fix checkout crash",    "value": 9, "time": 9,  "risk": 8, "size": 3},
    {"item": "Dark theme",            "value": 2, "time": 1,  "risk": 1, "size": 3},
]
for it in items:
    it["cost_of_delay"] = it["value"] + it["time"] + it["risk"]
    it["wsjf"] = it["cost_of_delay"] / it["size"]
for it in sorted(items, key=lambda x: x["wsjf"], reverse=True):
    print(f"{it['wsjf']:5.1f}  CoD {it['cost_of_delay']:2}  size {it['size']:2}  {it['item']}")
```

```text
 14.0  CoD 14  size  1  Holiday opening hours
  8.7  CoD 26  size  3  Fix checkout crash
  2.1  CoD 17  size  8  Card payments
  1.3  CoD  4  size  3  Dark theme
  0.8  CoD 11  size 13  Loyalty programme
```

A small, time-critical item (holiday hours before the holidays) and the crash fix come first; the big loyalty programme waits. Scores are relative judgements: use them to structure the conversation, not as objective truth.

## Story mapping

A **story map** (Jeff Patton) arranges stories along the user's journey (columns: browse → choose → order → pay → collect) and by priority (rows). The top row across the journey forms a **walking skeleton** or minimal release that works end to end; lower rows are later releases. It prevents building one feature perfectly while the journey as a whole doesn't work.

## Saying no

The Product Owner must decline or postpone many requests. Explain the reasoning (goal, value, cost of delay), keep a visible "not now" list, and revisit it periodically.

## Common mistakes

- **No regular refinement**, so planning drags.
- **Everything is a Must.**
- **Ordering by who shouts loudest.**
- **Huge backlogs** of hundreds of stale items.

## Try it

Create a story map for an online grocery ordering app (four or five journey steps) and identify the first release slice.

Possible answer: journey: browse products → add to cart → choose delivery slot → pay → track order. First release: browse a category list, add/remove items, pick from fixed slots, pay by card, receive an SMS when the courier leaves. Later rows: search and filters, saved favourites, dynamic slots, SBP payments, live courier map.

## Summary

- Refine continuously so top items are ready; keep the backlog DEEP and pruned.
- Prioritise with value, cost of delay, MoSCoW, value/effort and WSJF, as aids to judgement.
- Story maps show the user journey and the first end-to-end release; Product Owners must say "not now".

## Key terms

- **Backlog refinement:** Ongoing clarification, sizing and ordering of items.
- **Cost of Delay:** Value lost by waiting.
- **WSJF:** Cost of Delay divided by job size.
- **MoSCoW:** Must, Should, Could, Won't prioritisation.
- **Story map:** Stories arranged by user journey and release.
