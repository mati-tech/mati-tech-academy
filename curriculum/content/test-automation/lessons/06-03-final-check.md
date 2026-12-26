---
title: Final check
module: 6
position: 3
minutes: 40
objectives:
  - Review the main ideas of the whole course
  - Plan test automation for a product
  - Show the course outcomes in a final quiz
skills: [test-automation-frameworks, ui-api-test-automation, test-pipeline-quality]
sources:
  - title: "pytest documentation"
    url: https://docs.pytest.org/en/stable/
  - title: "Playwright for Python documentation"
    url: https://playwright.dev/python/docs/intro
  - title: "Ham Vocke: The practical test pyramid"
    url: https://martinfowler.com/articles/practical-test-pyramid.html
---

## Why this matters

You've built up test automation from strategy to production: frameworks, API and contract tests, test data, Playwright and page objects, flaky tests, property-based and mutation testing, visual, accessibility and performance checks, CI pipelines, reporting, testing in production, a case study and leadership. This lesson pulls them together into a plan and ends with the final quiz.

## The course in one page

| Module | Key ideas |
|---|---|
| 1. Foundations | Fast trusted feedback; the pyramid; risk-based strategy and ROI; pytest fixtures, parametrisation and markers |
| 2. API and integration | Status, schema, auth and rule checks; factories and isolation; doubles and consumer-driven contracts |
| 3. UI | Playwright locators and auto-waiting; page objects; measuring and fixing flakiness |
| 4. Stronger tests | Properties and shrinking; mutation testing beyond coverage; visual, accessibility and performance checks |
| 5. Pipelines | Staged CI, sharding by duration, gates; reports and health metrics; flags, canaries and synthetic monitoring |
| 6. Practice | Bug-history-driven plans; honest business cases; ownership in teams |

## Worked example: an automation plan

**Situation:** a clinic booking web app (patients book, reschedule and cancel appointments; staff manage calendars), releasing monthly with a three-day manual regression.

1. **Risks**: double bookings, wrong time zones, cancellations not freeing slots, patients seeing others' appointments, notification failures, accessibility for older and disabled patients.
2. **Unit**: slot calculation, time zones and daylight-saving changes (property tests), cancellation rules.
3. **API**: booking, rescheduling, cancelling with concurrency (two patients booking the same slot), authorisation between patients and staff roles, idempotency.
4. **Contracts**: SMS/email provider and the calendar sync service.
5. **UI**: three Playwright journeys (book, reschedule, cancel) on Chromium, Firefox and WebKit with page objects; axe checks on all booking pages; visual checks of the calendar.
6. **CI**: unit and API on every pull request (under 8 minutes), UI sharded after merge, nightly cross-browser and mutation tests on booking rules; JUnit reports and a flakiness dashboard.
7. **Production**: synthetic booking with a test clinic every 10 minutes, feature flags for new booking rules, canary releases; exploratory sessions before releases focused on new features.

## Common mistakes

- **UI-heavy suites** for logic that belongs lower.
- **No isolation**, so parallel runs fail.
- **Living with flaky tests.**
- **Coverage targets** instead of risk coverage.
- **No measurement** of the automation's effect.

## Try it

In six lines, plan automation for a mobile banking app's "send money to a friend" feature.

Possible answer: (1) unit: limits, fees, currency conversion and rounding with table-driven and property tests; (2) API: transfer creation, confirmation with 2FA, insufficient funds, duplicate submissions (idempotency keys), authorisation, fraud-check timeouts; (3) contracts: the mobile app's expectations of the API, and the core banking and notification services; (4) UI: a couple of journeys on Android and iOS with Appium or the platforms' UI test frameworks, plus accessibility checks; (5) CI gates with fast unit/API stages and device-farm UI runs after merge; (6) production: synthetic small transfers between test accounts, feature-flagged rollout and monitoring of failure rates.

## Where to go next

- Courses here: Software Testing Fundamentals, Performance Testing and Tuning, CI/CD Pipelines, Secure Coding and Application Security, Building Apps with React (testing front ends), Monitoring and Observability.
- Practice: automate a real open-source app's critical journey with Playwright and contribute tests upstream; try Hypothesis and mutmut on your own code.
- Certifications: ISTQB Certified Tester Test Automation Engineering, ISTQB Advanced Test Analyst.

## Summary

- Trusted, fast automated feedback comes from a risk-based strategy, the right test levels and isolated, readable tests.
- API, contract and a few resilient UI tests, strengthened by property, mutation, visual and accessibility checks, catch most bugs early.
- Pipelines, reporting, production checks and good leadership keep suites fast, healthy and valuable.

## Key terms

- **Automation plan:** The tests to build at each level for a product's risks.
- **Concurrency test:** A test of simultaneous operations, such as double bookings.
- **Device farm:** A service running tests on many real mobile devices.
- **Risk coverage:** The share of important risks with automated checks.
- **Health dashboard:** A view of suite duration, flakiness and pass rates over time.
