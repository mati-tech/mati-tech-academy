---
title: Test, optimise and make accessible
kind: homework
submit: [link, text]
points: 15
minutes: 240
---

## Task

1. Write at least eight React Testing Library tests (with Vitest and MSW) covering the catalogue filters, cart, checkout validation and the course page's loading, error and success states.
2. Profile the app with React DevTools; find and fix at least one unnecessary re-render or slow calculation, with before/after evidence.
3. Lazy-load one rarely used route.
4. Run axe (browser extension or `@axe-core/react`) and Lighthouse; fix all critical accessibility issues; check keyboard-only use and focus handling for a dialog.
5. Report the changes with screenshots or numbers.

## What to hand in

A link to the repository and a text report.

## How it's graded

| Criterion | Points |
| --- | --- |
| Behaviour-focused tests with MSW | 5 |
| Measured performance fix | 4 |
| Code splitting | 2 |
| Accessibility fixes and keyboard testing | 4 |
