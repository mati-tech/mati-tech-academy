---
title: Deploying and observing LLM apps
module: 6
position: 2
minutes: 30
objectives:
  - Wrap LLM features in an API service
  - Log, trace and monitor quality, cost and errors
  - Roll out changes safely with versions and fallbacks
skills: [llm-evaluation-safety, llm-application-building]
sources:
  - title: "OpenTelemetry: Semantic conventions for generative AI"
    url: https://opentelemetry.io/docs/specs/semconv/gen-ai/
  - title: "FastAPI documentation"
    url: https://fastapi.tiangolo.com/
  - title: "Langfuse documentation (LLM observability)"
    url: https://langfuse.com/docs
---

## Why this matters

An LLM feature in production fails in ways ordinary code doesn't: answers silently get worse after a model update, costs spike from one heavy user, a provider has an outage, a prompt change breaks an edge case. Good deployment practice (a clean service boundary, rich observability and careful rollouts) lets you notice and fix these quickly.

## The service boundary

Put LLM logic in your back end behind your own API (for example a FastAPI service):

```text
browser / app ──> POST /api/assistant ──> your service
                                          ├─ auth, rate limit, input guardrails
                                          ├─ retrieval, prompt template (versioned)
                                          ├─ LLM provider (with timeout, retries, fallback model)
                                          ├─ output validation and guardrails
                                          └─ logging, tracing, metrics
```

The client never sees API keys, prompts or provider details; you can change models without changing the app. Return a request id the user can quote to support.

## What to log for every request

- Request id, user (pseudonymised), feature, timestamp.
- Prompt template version, model and parameters.
- Retrieved document ids, tool calls and results (or summaries).
- Input/output tokens, cost, latency (time to first token, total), number of steps and retries.
- Stop reason, validation result, guardrail flags, errors.
- User feedback (thumbs up/down, corrections).

Redact personal data (lesson 5.3) and set retention limits. **Traces** link the steps of one request (retrieval → model → tool → model) so you can see where time and errors occur; OpenTelemetry has conventions for generative AI spans, and tools such as Langfuse, LangSmith, Arize Phoenix or Helicone specialise in LLM traces.

## Metrics and alerts

| Metric | Alert when |
| --- | --- |
| Error rate, provider timeouts | Above normal for 5 minutes |
| Latency p95 | Over your target (for example 8 s) |
| Cost per hour / per user | Above budget |
| Validation failures, guardrail triggers | Rising |
| User feedback score | Dropping |
| Eval score on sampled production traffic | Below threshold |

## Rolling out changes safely

- **Pin model versions** where providers offer dated snapshots; read deprecation notices and test replacements with your evals before the old model is retired.
- Treat prompt, model and retrieval changes like code: review, eval in CI, then deploy.
- **Gradual rollout / A-B tests**: send 5–10% of traffic to the new version, compare metrics and feedback, then expand.
- **Feature flags** to switch versions instantly.
- **Fallbacks**: a second model or provider when the primary fails; a degraded mode ("search results without an AI summary") when all fail; a clear message rather than a hang.

## Operating responsibly

Keep a runbook (what to do when the provider is down, costs spike or harmful output is reported), review a sample of conversations regularly, and maintain the eval set as the product evolves.

## Common mistakes

- **Calling providers directly from the browser.**
- **Logging nothing about prompts and versions**, so regressions can't be traced.
- **Letting the provider's default model change silently.**
- **No fallback**, so a provider outage becomes your outage.

## Try it

Write the deployment checklist for launching the RAG assistant from module 3 to all students of a university.

Possible answer: back-end API with authentication and per-user rate limits; prompts versioned; pinned model with a fallback; retrieval filtered by user permissions; logging of request id, versions, documents, tokens, cost, latency and feedback with PII redaction and 30-day retention; dashboards and alerts on errors, latency, cost and feedback; eval suite in CI; 10% rollout for a week; runbook and a "report a problem" button.

## Summary

- Keep LLM logic behind your own back-end API with auth, limits, guardrails and validation.
- Log versions, tokens, cost, latency, retrievals, tool calls and feedback; trace multi-step requests; alert on key metrics.
- Pin models, eval every change, roll out gradually with flags and fallbacks, and keep a runbook.

## Key terms

- **Observability:** Understanding a system from its logs, metrics and traces.
- **Trace:** The linked steps of one request.
- **Model pinning:** Using a fixed model version.
- **A/B test:** Comparing two versions on split traffic.
- **Fallback:** An alternative path when the main one fails.
