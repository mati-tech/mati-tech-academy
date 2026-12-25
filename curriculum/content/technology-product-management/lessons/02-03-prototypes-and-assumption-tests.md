---
title: Prototypes and assumption tests
module: 2
position: 3
minutes: 35
objectives:
  - Choose the right prototype
  - Test value and usability cheaply
  - Decide from evidence
skills: [product-discovery, product-metrics-experimentation]
sources:
  - title: "Nielsen Norman Group: Why you only need to test with 5 users"
    url: https://www.nngroup.com/articles/why-you-only-need-to-test-with-5-users/
  - title: "Strategyzer: Testing Business Ideas (experiment library)"
    url: https://www.strategyzer.com/library/testing-business-ideas-book
  - title: "Alberto Savoia: The Right It (pretotyping)"
    url: https://www.albertosavoia.com/therightit.html
---

## Why this matters

Building a feature to find out whether people want it is the most expensive experiment there is. Most product ideas don't work as intended, so the goal is to learn which ones do with the smallest possible investment: a sketch, a clickable prototype, a landing page, a manual service behind the scenes. Teams that test cheaply can try ten ideas in the time others build one.

## Matching the test to the question

| Question | Test | Cost |
|---|---|---|
| Do people understand the concept? | Sketches or storyboards shown in interviews | Hours |
| Can they use it? | Clickable prototype (Figma), usability test with 5 users per round | Days |
| Do they want it enough to act? | **Fake door** (a button or menu item that measures clicks, then explains it's coming), landing page with sign-up | Days |
| Will they pay? | Pre-orders, pricing page test, letter of intent (B2B) | Days–weeks |
| Does the service deliver value? | **Concierge** (deliver it manually to a few customers) or **Wizard of Oz** (looks automated, humans behind it) | Weeks |
| Does it move the metric at scale? | A/B test of a real implementation (lesson 4.3) | Weeks |

Usability testing with about five users per round finds most major problems in a design (Nielsen Norman Group's well-known finding); run several small rounds and fix in between.

## Setting success criteria in advance

Before running a test, write down what result would count as success, so you don't reinterpret results afterwards. Example: a fake-door "Import products from marketplace" button on the dashboard of new shops.

```python
from statistics import NormalDist
import math

def wilson(successes, n, conf=0.95):
    z = NormalDist().inv_cdf(1 - (1 - conf) / 2)
    p = successes / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - half, centre + half

threshold = 0.10          # decided before the test: build it if at least 10% of new shops click
for clicks, shown in [(9, 60), (41, 300), (152, 1200)]:
    lo, hi = wilson(clicks, shown)
    verdict = "above threshold" if lo > threshold else "below threshold" if hi < threshold else "inconclusive, need more data"
    print(f"{clicks:3}/{shown:4} clicked = {clicks / shown:5.1%}, 95% interval [{lo:5.1%}, {hi:5.1%}] -> {verdict}")
```

```text
  9/  60 clicked = 15.0%, 95% interval [ 8.1%, 26.1%] -> inconclusive, need more data
 41/ 300 clicked = 13.7%, 95% interval [10.2%, 18.0%] -> above threshold
152/1200 clicked = 12.7%, 95% interval [10.9%, 14.7%] -> above threshold
```

With 60 views the result is too uncertain to decide; with 300 it already clears the bar, and 1,200 views narrow the interval further (useful if you also want a good estimate of the size of demand). Plan sample sizes accordingly, and combine numbers with qualitative follow-up (what did people expect when they clicked?). Be honest with users in fake-door tests: show a message that the feature is being considered and offer to notify them.

## Deciding from evidence

After each test: did the assumption hold? If yes, move to the next riskiest assumption or build; if no, change the solution or pick another; if inconclusive, decide whether more evidence is worth the cost. Keep a simple log of tests, results and decisions, and share it with stakeholders: it builds trust that decisions aren't arbitrary.

## Common mistakes

- **Prototypes that are too polished**, so people comment on colours instead of the concept, or too rough for usability questions.
- **No success criteria** before the test.
- **Leading the participant** during usability tests ("click the blue button").
- **Tiny samples treated as proof**, or huge samples for questions five users can answer.
- **Deceptive tests** that annoy users or break trust.

## Try it

You want to know whether restaurant owners would pay for automatic menu translation into five languages. Design two cheap tests with success criteria.

Possible answer: (1) Landing page and ad aimed at restaurant owners, describing the service with a price (for example 990 roubles a month) and a "start free trial" button; success: at least 5% of visitors click start trial and 30% of those leave contact details, measured over about 500 visitors. (2) Concierge test: offer 10 restaurants translated menus done manually (with a translator and machine translation) for a month at a reduced price; success: at least 6 pay, and at least 4 renew after a month. Follow up with interviews to understand reasons either way.

## Summary

- Match the cheapest adequate test to the question: sketches, clickable prototypes, fake doors, landing pages, pre-orders, concierge or Wizard of Oz, and A/B tests for scale.
- Write success criteria in advance and size samples so results are conclusive; use intervals, not single percentages.
- Decide from evidence, log tests and decisions, and keep tests honest with users.

## Key terms

- **Prototype:** A representation of a product used to learn before building.
- **Usability test:** Watching users try to complete tasks with a design.
- **Fake door test:** Measuring interest through an entry point to a not-yet-built feature.
- **Concierge test:** Delivering the service manually to learn.
- **Wizard of Oz test:** A seemingly automated service run by people behind the scenes.
- **Success criterion:** The pre-agreed result that counts as validation.
