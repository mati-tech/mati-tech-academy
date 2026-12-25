---
title: Launching products
module: 5
position: 2
minutes: 30
objectives:
  - Plan a launch
  - Work with marketing, sales and support
  - Run staged rollouts
skills: [product-strategy-roadmapping]
sources:
  - title: "Atlassian: Product launch checklist"
    url: https://www.atlassian.com/agile/product-management/product-launch
  - title: "LaunchDarkly: progressive delivery and feature flags"
    url: https://launchdarkly.com/blog/what-is-progressive-delivery-all-about/
  - title: "Product Marketing Alliance: go-to-market strategy"
    url: https://www.productmarketingalliance.com/
---

## Why this matters

Shipping code isn't the same as launching a product. A great feature that customers don't hear about, that support can't explain, or that breaks under real load doesn't create value. A launch coordinates engineering, marketing, sales, support, legal and operations so customers discover, understand and successfully use what you built, and it should be planned with the same care as the build.

## Release and launch

- **Release**: the technical act of making code available (often gradually, behind feature flags).
- **Launch**: the market event: announcing, explaining, enabling customers.

Decoupling them lets you release early to a few users, learn and fix problems, and launch broadly when ready.

## Staged rollout

1. **Internal** (dogfooding): employees use it first.
2. **Beta / early access**: a few friendly customers, with direct feedback channels.
3. **Percentage rollout**: 5% → 25% → 50% → 100% of users, watching metrics and errors; roll back with a flag if guardrails break.
4. **General availability** and the public launch.

For high-risk changes (payments, data migrations), prepare rollback plans and monitoring dashboards in advance.

## The launch checklist

- **Positioning and messaging**: who it's for, what problem it solves, why it's better; short and in customers' language (product marketing leads, PM supplies insight).
- **Channels**: in-app announcements, email, blog, social media, partners, sales conversations; matched to the segment.
- **Sales enablement**: talking points, demo, objection handling, what not to promise.
- **Support readiness**: help articles, FAQs, internal training, expected question volume, escalation path.
- **Legal and compliance**: terms, privacy notice updates, accessibility, regulatory checks.
- **Operations**: capacity, monitoring, on-call coverage on launch day.
- **Measurement**: launch goals (adoption, activation, impact on outcome metrics) and dashboards.
- **Launch tiers**: not everything needs a big launch; tier launches (major, minor, silent) by impact.

## After the launch

Watch adoption and quality closely for the first weeks, collect feedback from support and sales, fix problems quickly, and hold a short retrospective: did we hit the launch goals? what would we do differently?

## Common mistakes

- **Release and launch on the same day** with no gradual rollout.
- **Support finds out from customers.**
- **Marketing messages that describe features**, not customer problems.
- **No success measures** for the launch.
- **Big launches for small changes** (and small effort for big ones).

## Try it

Plan the launch of "profit per product" reports for a shop builder with 20,000 shops.

Possible answer: release to internal test shops, then a beta with 200 active shops (in-app invitation) for two weeks, collecting feedback through a short survey and interviews; fix issues; percentage rollout to all shops over a week with error and performance monitoring. Launch tier: major. Messaging: "Know what makes you money: see profit for every product, every evening." Channels: in-app announcement and guided tour, email to active shops, blog post with a short video, social media. Support: help article, training session, FAQ on costs input. Goals: 30% of active shops view the report within 30 days; 10% enter product costs; no increase in support tickets per shop above 5%. Retrospective after one month.

## Summary

- Separate release (technical, gradual) from launch (market event), using internal, beta and percentage rollouts with flags.
- Plan positioning, channels, sales and support enablement, legal, operations and measurement; tier launches by impact.
- Monitor closely after launch, gather feedback and run a retrospective.

## Key terms

- **Release:** Making code available to users.
- **Launch:** The coordinated market introduction of a product or feature.
- **Staged rollout:** Releasing to growing shares of users.
- **Beta:** Early access for a limited group.
- **Positioning:** How a product is described relative to customer needs and alternatives.
- **Sales enablement:** Preparing sales teams to sell the product.
