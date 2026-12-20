---
title: How LLMs work for builders
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Explain tokens, context windows and next-token prediction
  - Describe temperature and other sampling settings
  - Choose a model by capability, cost and latency
skills: [llm-application-building]
sources:
  - title: "Anthropic: Models overview"
    url: https://docs.claude.com/en/docs/about-claude/models/overview
  - title: "OpenAI: Tokenizer and token counting"
    url: https://platform.openai.com/tokenizer
  - title: "Vaswani et al.: Attention Is All You Need"
    url: https://arxiv.org/abs/1706.03762
---

## Why this matters

You don't need to train a model to build with one, but you do need an accurate mental model of what it does. Most surprises in LLM applications (cut-off answers, invented facts, inconsistent output, high bills) come from not understanding tokens, context windows and sampling.

## Next-token prediction

A large language model is a neural network (a **transformer**) trained on huge amounts of text to predict the next **token** given the tokens before it. Generating an answer means repeating that prediction: pick a token, append it, predict again, until a stop condition.

Then models are further trained (instruction tuning, reinforcement learning from human feedback and other methods) to follow instructions, hold conversations, use tools and refuse harmful requests. That's why the same base technology behaves like an assistant.

Consequences for builders:

- The model produces **plausible** text, not verified facts. It can **hallucinate**: state wrong things fluently. Ground answers in your data (module 3) and check important outputs.
- The model knows only what was in its training data up to a **knowledge cutoff**, plus whatever you put in the prompt.
- It has **no memory between API calls**: every request must contain everything it needs.

## Tokens

Models read and write **tokens**: pieces of words. In English one token is roughly 3–4 characters or about three quarters of a word; other languages and code often need more tokens per word. You pay per token (input and output priced separately), and limits are measured in tokens.

```python
def estimate_tokens(text, chars_per_token=4):
    """Rough estimate only: use the provider's token counter for exact numbers."""
    return max(1, round(len(text) / chars_per_token))

samples = {
    "English": "Please summarise this support ticket in two sentences.",
    "Russian": "Пожалуйста, кратко изложите эту заявку в двух предложениях.",
    "JSON": '{"ticket_id": 4821, "status": "open", "priority": "high"}',
}
for name, text in samples.items():
    print(f"{name:8} {len(text):3} chars ~{estimate_tokens(text):3} tokens")
```

```text
English   54 chars ~ 14 tokens
Russian   59 chars ~ 15 tokens
JSON      57 chars ~ 14 tokens
```

A character-based estimate hides an important difference: real tokenizers usually split Russian, Arabic or Chinese text into more tokens per word than English, so the same message can cost more. Tokenizers also differ by model; providers offer token-counting endpoints or libraries. Treat the estimate above as a planning tool only.

## The context window

The **context window** is the maximum number of tokens a model can consider in one request: system prompt + conversation + documents + tool results + the answer it writes. Modern models handle from tens of thousands to around a million tokens, but:

- Longer inputs cost more and take longer.
- Quality can drop when the important detail is buried in a huge context.
- The **output limit** (`max_tokens`) is separate and smaller; if an answer stops mid-sentence, check whether it hit that limit (the API reports a stop reason).

## Sampling settings

At each step the model gives probabilities for possible next tokens; **sampling** chooses one.

- **Temperature** (often 0–1): low values make output more focused and repeatable; higher values more varied and creative. Use low values for extraction and classification, moderate for writing.
- **Top-p / top-k**: limit choices to the most likely tokens. Usually adjust temperature *or* top-p, not both.
- **Stop sequences**: strings that end generation.
- Even at temperature 0, outputs are not guaranteed identical across calls or model versions. Design for variation.

Some newer models also offer **extended thinking / reasoning** modes that spend extra tokens reasoning before answering: better for hard problems, slower and more expensive.

## Choosing a model

| Factor | Questions |
| --- | --- |
| **Capability** | How hard is the task? Reasoning, coding, long documents, languages, images? |
| **Cost** | Price per million input/output tokens × your expected volume |
| **Latency** | Time to first token and total time; smaller models are faster |
| **Context size** | Do your documents fit? |
| **Features** | Tool use, structured output, vision, caching, batch API |
| **Deployment** | Hosted API, cloud provider (Bedrock, Vertex AI, Azure), or open-weight models you run yourself (Llama, Mistral, Qwen, Gemma via Ollama or vLLM) for privacy or cost |
| **Data policy** | Where data is processed and retained; contracts for business use |

Providers usually offer a family: a large, most capable model; a balanced mid-size model; and a small, fast, cheap one. A common pattern: start with a capable model to prove the feature works, build an evaluation set (lesson 5.1), then test whether a smaller model passes it. Model names and prices change often: always check the provider's current model list.

## Common mistakes

- **Treating output as fact** without grounding or checks.
- **Assuming the model remembers** earlier requests.
- **Ignoring token costs** until the first bill.
- **High temperature for data extraction.**

## Try it

You're building a feature that extracts invoice number, date and total from 2,000 emailed invoices a day, each about 600 words. Which model size and temperature would you start with, and roughly how many input tokens per day is that?

Possible answer: start with a mid-size or small model at temperature 0 (extraction needs consistency, not creativity), validated against an evaluation set; 600 words ≈ 800 tokens plus a prompt of ~300 tokens ≈ 1,100 tokens × 2,000 ≈ 2.2 million input tokens per day, plus short JSON outputs.

## Summary

- LLMs predict tokens one at a time; they can hallucinate, have a knowledge cutoff and no memory between calls.
- Tokens drive cost and limits; the context window holds everything in a request; output length is limited separately.
- Use low temperature for precise tasks; choose models by capability, cost, latency, features and data policy.

## Key terms

- **Token:** A piece of text the model reads or writes.
- **Context window:** Maximum tokens per request.
- **Temperature:** Setting controlling randomness of output.
- **Hallucination:** Fluent but false output.
- **Open-weight model:** A model whose weights you can download and run.
