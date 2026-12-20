---
title: "Capstone: ship an LLM-powered application"
kind: capstone
submit: [link, text]
points: 100
minutes: 1800
---

## The brief

Build and deploy a complete application that uses LLMs to solve a real problem for a real group of users, for example a study assistant for a course, a support assistant for a small business, a document question-answering tool for a team, or an internal agent that automates a repetitive task. Use only data you're allowed to use.

## Requirements

**Product and design (15 points)**

- A one-page design: users, problem, why an LLM, alternatives considered, workflow-or-agent decision, risks.

**Core features (30 points)**

- Versioned prompts and validated structured output where code consumes results.
- At least one of: RAG over a document collection with citations, or tool use / an agent with at least three tools (an MCP server counts).
- Conversation context management and, if used, consented long-term memory.

**Quality and safety (25 points)**

- An evaluation suite (at least 50 cases, including injection and unanswerable cases) running in CI with a threshold.
- Defences mapped to the OWASP Top 10 for LLM applications: least privilege, confirmations, output escaping, PII redaction, guardrails and AI disclosure.

**Production (20 points)**

- Deployed behind your own API (for example FastAPI on Render) with authentication, rate limits and budgets.
- Logging and tracing of versions, tokens, cost, latency and feedback; a fallback model or degraded mode; pinned model versions.
- A measured cost and latency optimisation.

**Documentation (10 points)**

- README with setup, architecture diagram, evaluation results, known limitations and a runbook.

## What to hand in

A link to the repository and the deployed application, and a text summary with design decisions, evaluation results, cost per request and what you'd do next.

## How it's graded

| Criterion | Points |
| --- | --- |
| Product design | 15 |
| Core LLM features | 30 |
| Evaluation and safety | 25 |
| Production readiness | 20 |
| Documentation | 10 |
