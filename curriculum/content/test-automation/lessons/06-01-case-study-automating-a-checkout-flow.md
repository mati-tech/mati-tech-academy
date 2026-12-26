---
title: "Case study: automating a checkout flow"
module: 6
position: 1
minutes: 45
objectives:
  - Plan automation for a critical flow
  - Combine test levels
  - Measure the effect
skills: [test-automation-frameworks, ui-api-test-automation, test-pipeline-quality]
sources:
  - title: "Ham Vocke: The practical test pyramid"
    url: https://martinfowler.com/articles/practical-test-pyramid.html
  - title: "Playwright for Python documentation"
    url: https://playwright.dev/python/docs/intro
  - title: "Stripe documentation: Testing (test cards and modes)"
    url: https://docs.stripe.com/testing
---

## Why this matters

Checkout is where an online shop makes its money, and where bugs cost the most: a broken discount rule loses margin, a failed payment step loses sales, a double charge loses customers and trust. This case study follows a team that went from slow manual regression testing of checkout to a layered automated suite, and shows how they decided what to automate where, using their own bug history.

## The starting point

- A web shop with 40,000 orders a month; checkout code changes several times a week.
- Regression testing: two testers spend two days per release on a 180-step manual checklist; releases happen every two weeks because of it.
- 50 UI tests in an old framework, 35 minutes, often red; most people ignore them.
- In the last six months, 23 checkout bugs reached production.

## Using bug history to choose levels

The team classified each escaped bug by the **lowest test level that could have caught it**. The example tallies them and turns the result into an automation plan:

```python
from collections import Counter
escaped = [  # (bug, lowest level that would have caught it)
 ("10% code applied after VAT instead of before", "unit"), ("free shipping threshold off by one cent", "unit"),
 ("rounding error on 3 x 0.10 items", "unit"), ("bundle discount stacked with sale price", "unit"),
 ("coupon accepted after expiry date", "unit"), ("tax wrong for Kazakhstan addresses", "unit"),
 ("order API accepted negative quantity", "api"), ("payment retried twice, double charge", "api"),
 ("other user's address visible via order ID", "api"), ("500 error when cart has 51 items", "api"),
 ("stock not released after cancelled payment", "api"), ("currency field missing in order response", "contract"),
 ("mobile app crashed on new 'discounts' array format", "contract"), ("payment provider changed error codes", "contract"),
 ("Pay button hidden on small screens after CSS change", "ui"), ("address autocomplete broke form submission", "ui"),
 ("Safari: date picker unusable", "ui"), ("3-D Secure popup blocked, order stuck", "e2e"),
 ("confirmation email had wrong total", "e2e"), ("promo banner covered checkout button", "ui"),
 ("slow checkout after new fraud check (4 s)", "performance"), ("screen reader could not reach Pay button", "accessibility"),
 ("checkout failed in one region after DNS change", "production monitoring")]
by_level = Counter(level for _, level in escaped)
for level, n in by_level.most_common(): print(f"{level:22} {n:2d} bugs ({n / len(escaped):.0%})")
plan = {"unit": "price, discount, tax, shipping rules: property-based + table-driven tests",
        "api": "order and payment API tests incl. authorisation, idempotency, limits",
        "contract": "consumer contracts with mobile app and payment provider",
        "ui": "5 Playwright journeys x 3 browsers + visual checks of checkout pages",
        "e2e": "2 full journeys with payment sandbox and email capture, after merge",
        "performance": "latency budget on checkout API in CI", "accessibility": "axe checks on checkout pages",
        "production monitoring": "synthetic checkout every 5 min from 3 regions"}
print("\nplan:"); [print(f"  {lvl:22} -> {plan[lvl]}") for lvl, _ in by_level.most_common()]
```

```text
unit                    6 bugs (26%)
api                     5 bugs (22%)
ui                      4 bugs (17%)
contract                3 bugs (13%)
e2e                     2 bugs (9%)
performance             1 bugs (4%)
accessibility           1 bugs (4%)
production monitoring   1 bugs (4%)

plan:
  unit                   -> price, discount, tax, shipping rules: property-based + table-driven tests
  api                    -> order and payment API tests incl. authorisation, idempotency, limits
  ui                     -> 5 Playwright journeys x 3 browsers + visual checks of checkout pages
  contract               -> consumer contracts with mobile app and payment provider
  e2e                    -> 2 full journeys with payment sandbox and email capture, after merge
  performance            -> latency budget on checkout API in CI
  accessibility          -> axe checks on checkout pages
  production monitoring  -> synthetic checkout every 5 min from 3 regions
```

Nearly half the escaped bugs (11 of 23) were in pricing rules and API behaviour, and three more were broken contracts between systems: things the old UI suite was slow and poor at catching, and that unit and API tests check in milliseconds. A small number genuinely needed browsers (layout, Safari, popups), and a few needed checks outside the functional suite (performance, accessibility, production monitoring). The distribution of the plan follows the bugs, not a theory.

## The result after two quarters

- **~400 unit tests** (many generated by properties and tables) for pricing, running in 6 seconds.
- **~120 API tests** and **4 contracts**, 3 minutes with xdist.
- **5 UI journeys** on 3 browsers, sharded, 6 minutes after merge; 2 full end-to-end tests with the payment sandbox; visual and accessibility checks on checkout pages.
- Synthetic checkout monitoring in production.
- The manual checklist shrank to a 2-hour exploratory session per release; releases went from every two weeks to several per week.
- Escaped checkout bugs fell from 23 to 5 in the next six months; flaky failure rate under 1% after quarantining and fixing 11 tests.

## Common mistakes

- **Rebuilding the old UI suite** in a new tool instead of rethinking levels.
- **Ignoring bug history** when planning.
- **Using real payment methods** in tests.
- **Dropping exploratory testing entirely.**
- **Not measuring before and after.**

## Try it

The shop wants to add "buy now, pay later" with a third-party provider. Plan the tests by level in five bullets.

Possible answer: (1) unit: eligibility rules (amount limits, countries, customer age), instalment calculations and rounding; (2) API: creating and confirming BNPL orders, handling declines, timeouts and duplicate callbacks idempotently, authorisation; (3) contract: the provider's API responses and webhook payloads the shop relies on, verified against the provider's sandbox on a schedule; (4) UI: one journey per supported browser selecting BNPL and completing it with sandbox credentials, plus the error message when declined; (5) production: synthetic monitoring of the BNPL option and alerts on decline-rate changes, with a feature flag for gradual rollout.

## Summary

- Classify escaped bugs by the lowest level that could catch them, and let that history shape the automation plan.
- Combine unit, API, contract, few UI and end-to-end tests, plus non-functional and production checks.
- Measure before and after: pipeline time, release frequency, escaped defects and flakiness.

## Key terms

- **Critical flow:** A user journey essential to the business, such as checkout.
- **Escaped defect analysis:** Studying production bugs to improve testing.
- **Payment sandbox:** A provider's test environment with test cards.
- **Layered test suite:** Tests at several levels, each catching different bugs.
- **Release cadence:** How often software is released.
