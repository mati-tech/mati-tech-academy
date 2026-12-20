---
title: Cost, latency and caching
module: 6
position: 1
minutes: 30
objectives:
  - Reduce tokens and choose smaller models
  - Use prompt caching, batching and streaming
  - Set budgets and limits
skills: [llm-application-building, llm-evaluation-safety]
sources:
  - title: "Anthropic: Prompt caching"
    url: https://docs.claude.com/en/docs/build-with-claude/prompt-caching
  - title: "Anthropic: Batch processing"
    url: https://docs.claude.com/en/docs/build-with-claude/batch-processing
  - title: "OpenAI: Latency optimization"
    url: https://platform.openai.com/docs/guides/latency-optimization
---

## Why this matters

A feature that costs a cent per request is cheap for 100 users and expensive for 100,000. Slow answers lose users. Cost and latency are design constraints from day one, and the main levers are easy: fewer tokens, the right model, caching and batching.

## Where the money goes

Cost = input tokens × input price + output tokens × output price (output is usually several times more expensive per token). Big contributors:

- Long system prompts and documents resent on every call.
- Long conversation histories (lesson 2.3).
- RAG with too many chunks.
- Verbose answers and reasoning tokens.
- Agents with many steps.

## Levers

| Lever | Effect |
| --- | --- |
| **Smaller model** for simple tasks (classification, extraction, routing) | Often 5–20× cheaper and faster; prove with evals |
| **Routing**: cheap model first, escalate hard cases to a bigger one | Pay for power only when needed |
| **Shorter prompts and outputs**: tight instructions, `max_tokens`, "answer in 2 sentences" | Fewer tokens |
| **Prompt caching**: provider caches a long, unchanging prefix (system prompt, documents, tools) | Cached input tokens cost a fraction and are faster |
| **Response caching** in your app: identical or near-identical requests get stored answers | No model call at all |
| **Batch API** for non-urgent jobs | Typically around half price |
| **Streaming** | Faster *perceived* latency |
| **Parallel calls** for independent sub-tasks | Lower total latency |

For prompt caching, put stable content **first** (instructions, tool definitions, documents) and variable content (the user's question) last, so the prefix is identical across calls.

## A response cache with cost tracking

```python
import hashlib, json

PRICE_IN, PRICE_OUT = 3.00, 15.00          # example $ per million tokens; check your provider

class CachedLLM:
    def __init__(self, llm):
        self.llm, self.cache, self.spent, self.calls = llm, {}, 0.0, 0
    def key(self, model, system, question):
        normalised = " ".join(question.lower().split())
        return hashlib.sha256(json.dumps([model, system, normalised]).encode()).hexdigest()
    def ask(self, model, system, question):
        k = self.key(model, system, question)
        if k in self.cache:
            return self.cache[k], "cache"
        text, tin, tout = self.llm(model, system, question)
        self.calls += 1
        self.spent += tin / 1e6 * PRICE_IN + tout / 1e6 * PRICE_OUT
        self.cache[k] = text
        return text, "model"

def fake_llm(model, system, question):
    return f"Answer to: {question.strip()}", 1200, 150      # pretend usage: 1,200 in, 150 out

llm = CachedLLM(fake_llm)
questions = ["What are your opening hours?", "what are your  opening hours?",
             "Do you repair e-bikes?", "What are your opening hours?"]
for q in questions:
    _, source = llm.ask("small-model", "You are a shop assistant.", q)
    print(f"{source:5}  {q}")
print(f"model calls: {llm.calls} of {len(questions)}, spent ≈ ${llm.spent:.4f}")
print(f"projected for 100,000 requests at this hit rate: ≈ ${llm.spent / len(questions) * 100_000:.2f}")
```

```text
model  What are your opening hours?
cache  what are your  opening hours?
model  Do you repair e-bikes?
cache  What are your opening hours?
model calls: 2 of 4, spent ≈ $0.0117
projected for 100,000 requests at this hit rate: ≈ $292.50
```

Cache only answers that don't depend on the user or on changing data, give cache entries an expiry, and invalidate them when the source documents change. **Semantic caches** match similar (not just identical) questions using embeddings, with a careful similarity threshold.

## Latency

Measure **time to first token** and **total time**. Improve with streaming, smaller or faster models, shorter outputs, fewer sequential calls (combine steps or run them in parallel), prompt caching, keeping retrieval fast (indexes) and placing your service near the provider's region.

## Budgets and limits

- Per-user and per-feature **rate limits** and daily token budgets (prevents abuse and runaway agents: OWASP LLM10).
- Provider **spending limits and alerts**.
- Dashboards of cost per request, per user and per feature (next lesson).

## Common mistakes

- **Using the largest model for everything.**
- **Variable content at the start of the prompt**, breaking prompt caching.
- **Caching personalised answers** and showing them to other users.
- **No budgets**, discovering costs on the invoice.

## Try it

An FAQ assistant gets 50,000 questions a day; 40% repeat common questions; each call sends a 3,000-token system prompt with the FAQ and gets 200-token answers. Propose three changes and estimate the effect.

Possible answer: (1) response cache for repeated questions removes about 40% of calls; (2) prompt caching for the 3,000-token FAQ prefix makes most of the remaining input tokens cheap cached reads; (3) test a smaller model with evals and route only complex questions to the larger one. Together these can cut cost by well over half and reduce latency.

## Summary

- Cost comes from input and output tokens; long prompts, histories, chunks and agent steps add up.
- Use smaller models with routing, shorter prompts and outputs, prompt and response caching, batching, streaming and parallelism.
- Measure latency, set rate limits and budgets, and watch costs per feature.

## Key terms

- **Prompt caching:** Reusing a processed prompt prefix at lower cost.
- **Response cache:** Storing answers to reuse for identical requests.
- **Model routing:** Sending requests to different models by difficulty.
- **Time to first token:** Delay before output starts.
- **Token budget:** A limit on tokens per user or feature.
