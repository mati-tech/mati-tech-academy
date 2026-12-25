---
title: Growth and retention
module: 5
position: 3
minutes: 35
objectives:
  - Use growth loops and onboarding
  - Improve activation and retention
  - Grow responsibly without dark patterns
skills: [product-metrics-experimentation, product-discovery]
sources:
  - title: "Reforge: Growth loops are the new funnels"
    url: https://www.reforge.com/blog/growth-loops
  - title: "Nir Eyal: Hooked (and its ethics chapter)"
    url: https://www.nirandfar.com/hooked/
  - title: "Deceptive Design (Harry Brignull): types of dark patterns"
    url: https://www.deceptive.design/types
---

## Why this matters

Acquiring a new customer is usually far more expensive than keeping one, and a product that leaks users can't grow no matter how much is spent on marketing (lesson 5.1's churn sensitivity). Sustainable growth comes from customers who quickly experience value (**activation**), keep getting it (**retention**), and bring others (**loops**). It must be earned honestly: tricks that inflate numbers destroy trust and increasingly break the law.

## Activation and the "aha moment"

**Activation** is when a new user first experiences the core value: a shop's first sale, a team's first shared document, a learner's first completed lesson. Find the behaviours that predict retention in your data (users who do X within Y days retain much better), then design onboarding to get more users there faster:

- Remove steps that don't lead to value (do you need all that sign-up information now?).
- Use templates, sample data and sensible defaults.
- Guide the first success with checklists or a guided flow.
- Follow up with helpful, not nagging, messages.

## Retention

Look at retention curves by cohort (lesson 4.2): a curve that **flattens** means you have a core of users who keep getting value; a curve that keeps falling to zero means the product hasn't found its fit for that segment. Improve retention by deepening value (features for habitual use cases), building habits around real needs (a daily summary a shop owner actually reads), improving quality and speed, and understanding why people leave (exit surveys, churn interviews).

## Growth loops

A **growth loop** is a cycle where new users create the conditions for more new users:

- **Viral loop**: users invite others because the product is better together (shared documents, payment splitting).
- **Content loop**: users create content that search engines index, attracting new users (shop pages, reviews, Q&A).
- **Paid loop**: revenue from users funds acquisition of more users (works when LTV is well above CAC).
- **Sales loop**: customers' success stories feed sales.

Shop builder example: each published shop shows "Made with ShopBuilder" in its footer; some buyers are shop owners themselves who click and sign up; they publish shops, and the loop continues. Measure each step of the loop to see where it's weak.

## Responsible growth

**Dark patterns** manipulate users: hidden costs, forced continuity (free trials that silently become paid), confirmshaming ("No thanks, I don't like saving money"), hard-to-cancel subscriptions, sneaking items into baskets, fake urgency or scarcity, privacy settings defaulting to maximum sharing. They may lift short-term metrics but cause churn, complaints, chargebacks, regulatory fines (consumer protection and data protection authorities in the EU, US and Russia act against them) and lost trust. Use guardrail metrics and ethics checks (Technical Leadership lesson 6.1), and make cancellation as easy as sign-up.

## Common mistakes

- **Pouring money into acquisition** with leaky retention.
- **Long onboarding** before users see any value.
- **Engagement for its own sake** (notifications that annoy).
- **Copying growth tactics** that don't fit your product's loops.
- **Dark patterns** to hit targets.

## Try it

A meditation app has strong sign-ups but 85% of new users never return after day 2. What would you investigate and try?

Possible answer: investigate: what returning users did in their first session versus those who left (completed a full session? set a reminder? chose a goal?), where people drop in onboarding, what new users expected (interviews, exit surveys), technical problems (crashes, slow audio). Try: shorten onboarding to start a short session within a minute; let users pick a goal and time and offer a gentle reminder they opt into; recommend a 3-day starter series; measure day-7 retention by cohort with an A/B test; guardrails: notification opt-out and uninstall rates. Avoid guilt-tripping notifications.

## Summary

- Growth rests on activation (first value), retention (continued value) and loops (users bringing users), not just acquisition spending.
- Find the behaviours that predict retention, design onboarding to reach them fast, and study cohort retention curves and churn reasons.
- Grow responsibly: avoid dark patterns, use guardrails, and make leaving as easy as joining.

## Key terms

- **Activation:** A new user's first experience of core value.
- **Aha moment:** The point where users understand the product's value.
- **Retention curve:** The share of a cohort still active over time.
- **Growth loop:** A self-reinforcing cycle producing new users.
- **Dark pattern:** A manipulative design practice.
