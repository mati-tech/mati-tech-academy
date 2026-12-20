---
title: An assistant that uses tools
kind: homework
submit: [link, text]
points: 20
minutes: 180
---

## Task

Build a command-line or web assistant for a small business (for example a bike shop or a library) with:

1. At least three tools: two read-only (look up an order, search products or opening hours) and one action (create a booking or a return request).
2. Tool schemas with clear descriptions; arguments validated with Pydantic; helpful error results.
3. A tool loop with a step limit and logging of every call.
4. User confirmation before the action tool runs, and a permission check that a user can only see their own records.
5. Tests with a fake model that requests tool calls, covering a success, an unknown order, a validation error and a refused action.

## What to hand in

A link to the code and a text answer with an example conversation transcript and the test output.

## How it's graded

| Criterion | Points |
| --- | --- |
| Well-designed tool definitions | 4 |
| Correct tool loop with limits and logging | 5 |
| Validation, errors and permissions | 5 |
| Confirmation for the action | 3 |
| Tests with a fake model | 3 |
