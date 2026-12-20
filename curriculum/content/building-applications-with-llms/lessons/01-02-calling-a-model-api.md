---
title: Calling a model API
module: 1
position: 2
minutes: 30
objectives:
  - Send messages with system, user and assistant roles
  - Stream responses and handle errors and rate limits
  - Estimate and control cost
skills: [llm-application-building]
sources:
  - title: "Anthropic: Messages API"
    url: https://docs.claude.com/en/api/messages
  - title: "OpenAI: Text generation guide"
    url: https://platform.openai.com/docs/guides/text
  - title: "Anthropic: Rate limits"
    url: https://docs.claude.com/en/api/rate-limits
---

## Why this matters

Every LLM feature starts with an API call. Doing it properly (keys kept secret, streaming for responsiveness, retries for temporary failures, limits on tokens and spending) is the difference between a demo and a feature you can put in front of users.

## The shape of a request

All major APIs share the same ideas:

- **Model**: which model to use.
- **System prompt**: instructions and context for the whole conversation.
- **Messages**: a list of turns with roles `user` and `assistant` (the model's earlier replies), sent in full each time.
- **Parameters**: `max_tokens` (required by some APIs), temperature, stop sequences, tools.
- **Response**: content blocks (text, tool calls), a **stop reason** (`end_turn`, `max_tokens`, `tool_use`...), and **usage** (input and output tokens).

With the Anthropic Python SDK (`pip install anthropic`), reading the key from the `ANTHROPIC_API_KEY` environment variable:

```text
import anthropic

client = anthropic.Anthropic()            # reads ANTHROPIC_API_KEY
response = client.messages.create(
    model="claude-sonnet-5-5",            # check the current model list
    max_tokens=500,
    temperature=0.2,
    system="You are a concise support assistant for a bicycle shop.",
    messages=[{"role": "user", "content": "My chain keeps slipping. What should I check?"}],
)
print(response.content[0].text)
print(response.stop_reason, response.usage.input_tokens, response.usage.output_tokens)
```

OpenAI's SDK (`client.responses.create(...)` or chat completions) and Google's Gemini SDK look similar. Many open-model servers (Ollama, vLLM) offer an OpenAI-compatible endpoint, so the same client code can point at a local model.

## Keys and configuration

- Keep API keys in **environment variables** or a secrets manager; never in code, Git or the browser. Front-end apps call **your** back end, which calls the provider.
- Use separate keys per environment and set **spending limits** in the provider console.

## Streaming

Without streaming, users wait for the whole answer. With streaming the server sends tokens as they're generated (server-sent events), so text appears immediately:

```text
with client.messages.stream(model="claude-sonnet-5-5", max_tokens=500,
                            messages=[{"role": "user", "content": "Explain gears simply."}]) as stream:
    for text in stream.text_stream:
        print(text, end="", flush=True)
```

In a web app, forward the stream to the browser (FastAPI `StreamingResponse`, server-sent events).

## Errors, rate limits and retries

| Error | Meaning | Action |
| --- | --- | --- |
| 400 | Bad request (invalid parameters, too long) | Fix the request; don't retry |
| 401 / 403 | Bad key or no permission | Fix configuration |
| 429 | Rate limit exceeded | Retry after the `retry-after` time, with backoff |
| 500 / 529 / overloaded | Provider problem | Retry with exponential backoff; fall back to another model |
| Timeout | Slow response | Retry once; use streaming for long outputs |

SDKs retry some errors automatically; configure `max_retries` and timeouts. Rate limits are measured in requests and tokens per minute; queue work or use **batch APIs** for large offline jobs (cheaper, results within hours).

## Testing without a key

Wrap the provider behind your own small interface, so tests and examples can use a fake. This also lets you switch providers:

```python
import time

class FakeLLM:
    """Stands in for a provider in tests: returns scripted replies and fails on demand."""
    def __init__(self, replies, fail_times=0):
        self.replies, self.fail_times, self.calls = list(replies), fail_times, 0
    def complete(self, system, messages, max_tokens=300):
        self.calls += 1
        if self.fail_times > 0:
            self.fail_times -= 1
            raise RuntimeError("429 rate limited")
        text = self.replies.pop(0)
        return {"text": text, "input_tokens": sum(len(m["content"]) // 4 for m in messages), "output_tokens": len(text) // 4}

def complete_with_retry(llm, system, messages, attempts=4, base_delay=0.01):
    for attempt in range(attempts):
        try:
            return llm.complete(system, messages)
        except RuntimeError as err:
            if "429" not in str(err) or attempt == attempts - 1:
                raise
            time.sleep(base_delay * 2 ** attempt)          # exponential backoff

llm = FakeLLM(["Check chain wear, cassette wear and derailleur adjustment."], fail_times=2)
reply = complete_with_retry(llm, "You are a bike shop assistant.",
                            [{"role": "user", "content": "My chain keeps slipping. What should I check?"}])
print(reply["text"], "| calls:", llm.calls)

PRICE_IN, PRICE_OUT = 3.00, 15.00                         # example $ per million tokens; check real prices
cost = reply["input_tokens"] / 1e6 * PRICE_IN + reply["output_tokens"] / 1e6 * PRICE_OUT
print(f"tokens in/out: {reply['input_tokens']}/{reply['output_tokens']}, cost ≈ ${cost:.6f}")
```

```text
Check chain wear, cassette wear and derailleur adjustment. | calls: 3
tokens in/out: 11/14, cost ≈ $0.000243
```

## Controlling cost

Cost = input tokens × input price + output tokens × output price. Keep `max_tokens` sensible, keep prompts short, don't resend huge documents unnecessarily (caching, lesson 6.1), log usage per request and per user, and set alerts.

## Common mistakes

- **API keys in front-end code.**
- **No `max_tokens` or timeouts.**
- **Retrying 400 errors** that will never succeed.
- **No usage logging**, so cost spikes are a surprise.

## Try it

Write a function `ask(question)` for a FastAPI endpoint that calls a model with a system prompt, a 10-second timeout, up to 3 retries on 429/5xx, and logs input/output tokens. Which parts would you fake in tests?

Possible answer: create the client once with the key from the environment and `timeout=10, max_retries=3`; `ask` builds the messages, calls `messages.create` with `max_tokens=400`, logs `response.usage` and returns `response.content[0].text`. In tests inject a fake client (like FakeLLM) that returns scripted replies and raises rate-limit errors, so no real calls or costs.

## Summary

- Requests contain a model, system prompt, the full message list and parameters; responses report a stop reason and token usage.
- Keep keys on the server, stream long answers, retry only temporary errors with backoff.
- Wrap providers behind your own interface for testing and switching; log usage and control cost.

## Key terms

- **System prompt:** Instructions that apply to the whole conversation.
- **Stop reason:** Why generation ended.
- **Streaming:** Receiving output as it's generated.
- **Rate limit:** Maximum requests or tokens per time period.
- **Batch API:** Cheaper asynchronous processing of many requests.
