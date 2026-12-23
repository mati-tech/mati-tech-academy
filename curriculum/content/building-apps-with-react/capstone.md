---
title: "Capstone: a complete React application"
kind: capstone
submit: [link, text]
points: 100
minutes: 1800
---

## The brief

Build and deploy a complete React application with a real back end (your own API or a public one): for example a learning platform front end, a booking app, a personal finance tracker, a recipe manager or an e-commerce store front. It must have at least five routes, authenticated and public areas, and create/update/delete operations.

## Requirements

**Architecture and code (30 points)**

- TypeScript strict; a clear component tree; state placed deliberately (local, lifted, context/reducer, server cache, URL); custom hooks for shared logic.
- Routing with nested layouts, URL state and a not-found page.

**Data (20 points)**

- Data fetching with a library (TanStack Query or framework loaders), mutations with cache invalidation, optimistic updates where sensible, loading, empty and error states, and runtime validation of API data.

**Quality (30 points)**

- Unit tests for pure logic, at least 15 component tests with React Testing Library and MSW, and one end-to-end test with Playwright.
- Accessibility: semantic HTML, labelled forms, focus management for dialogs and route changes, axe and Lighthouse results with no critical issues.
- Performance: a profiling report with at least one measured improvement; code splitting.

**Delivery (20 points)**

- CI (type check, lint, tests, build), deployment with correct fallback and caching (or an SSR framework deployment), environment configuration without secrets, error monitoring, and a README with architecture notes and screenshots.

## What to hand in

The live URL, a link to the repository and a short report (architecture, state decisions, testing, accessibility and performance results).

## How it's graded

| Criterion | Points |
| --- | --- |
| Architecture and code | 30 |
| Data | 20 |
| Quality | 30 |
| Delivery | 20 |
