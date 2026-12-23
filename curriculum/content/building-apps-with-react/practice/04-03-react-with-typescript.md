---
title: Routing, hooks and TypeScript
kind: homework
submit: [link, text]
points: 20
minutes: 300
---

## Task

Convert your app to TypeScript (strict mode) and make it a multi-page app:

1. React Router with a layout, catalogue (filters in search params), course details, lesson page (nested under the course layout), profile and a 404 page.
2. At least three custom hooks (for example `useDebouncedValue`, `useCourse(slug)`, `useLocalStorage`), each used in more than one place or clearly simplifying a component.
3. Types for all props, state and API data, with a discriminated union for request states and a schema (Zod) validating API responses.
4. No `any` and no type assertions on network data; the build passes `tsc --noEmit`.
5. Explain one bug that TypeScript caught.

## What to hand in

A link to the repository and a text answer with your explanation.

## How it's graded

| Criterion | Points |
| --- | --- |
| Routing with nested layouts and URL state | 6 |
| Useful custom hooks | 5 |
| Strict typing and runtime validation | 7 |
| Explanation | 2 |
