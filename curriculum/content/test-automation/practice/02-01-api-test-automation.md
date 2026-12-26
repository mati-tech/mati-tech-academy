---
title: Automate API tests
kind: homework
submit: [link, text]
points: 15
minutes: 210
---

## Task

1. Pick an API you can run locally (your own, or an open-source demo API such as a sample FastAPI or Spring Boot project).
2. Write API tests for at least three endpoints covering status codes, schemas, validation errors, authentication, authorisation between users and one business rule.
3. Make tests independent with factories and isolated data.
4. Write one consumer-driven contract (by hand or with Pact) for an endpoint a client depends on, and show it catching a breaking change.

## What to hand in

A repository link, and a text answer with run output and the contract-break demonstration.

## How it's graded

| Criterion | Points |
| --- | --- |
| API test coverage of risks | 5 |
| Isolation and test data | 3 |
| Contract test | 4 |
| Clear evidence | 3 |
