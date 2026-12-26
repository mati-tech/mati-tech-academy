---
title: Large language models and prompting
module: 5
position: 1
minutes: 40
objectives:
  - Explain how LLMs generate text
  - Control generation with sampling settings
  - Write effective prompts
skills: [nlp-applications]
sources:
  - title: "Holtzman et al.: The curious case of neural text degeneration (nucleus sampling, 2019)"
    url: https://arxiv.org/abs/1904.09751
  - title: "Anthropic: Prompt engineering overview"
    url: https://docs.claude.com/en/docs/build-with-claude/prompt-engineering/overview
  - title: "Ouyang et al.: Training language models to follow instructions with human feedback (2022)"
    url: https://arxiv.org/abs/2203.02155
---

## Why this matters

Large language models (LLMs) are decoder transformers (lesson 4.2) with billions of parameters, pretrained to predict the next token on vast text and then **instruction-tuned** and aligned with human feedback to follow requests helpfully and safely. They can classify, extract, summarise, translate, write and reason with no task-specific training, guided only by a **prompt**. Knowing how they generate text explains their strengths (fluency, flexibility) and weaknesses (confident errors, sensitivity to wording, cost), and how to control them.

## How generation works

1. The prompt is tokenised (lesson 1.3) and processed by the model.
2. The model outputs a score (logit) for every token in its vocabulary; softmax turns them into probabilities.
3. A **decoding strategy** picks the next token; it's appended and the process repeats until a stop condition.

Decoding settings:

- **Greedy**: always the most likely token; deterministic but can be repetitive.
- **Temperature**: divides logits before softmax; below 1 sharpens the distribution (more predictable), above 1 flattens it (more varied, more errors).
- **Top-k**: sample only from the k most likely tokens.
- **Top-p (nucleus)**: sample from the smallest set of tokens whose probabilities add up to p.

## Sampling settings in action

The example takes a model's next-token scores after the prompt "Your parcel will arrive" and shows how temperature and top-p change the choices:

```python
import numpy as np
tokens = ["tomorrow", "today", "soon", "on", "late", "Monday", "never", "by", "banana"]
logits = np.array([3.1, 2.6, 2.4, 1.9, 1.2, 1.0, 0.2, 0.9, -2.0])        # illustrative scores from a model
def probs(logits, t): z = logits / t; e = np.exp(z - z.max()); return e / e.sum()
for t in [0.3, 1.0, 1.5]:
    p = probs(logits, t); top = p.argsort()[::-1][:4]
    print(f"temperature {t}: " + ", ".join(f"{tokens[i]} {p[i]:.2f}" for i in top) + f" | 'banana' {p[-1]:.3f}")
def nucleus(p, top_p):
    order = p.argsort()[::-1]; keep = order[: np.searchsorted(np.cumsum(p[order]), top_p) + 1]
    return [tokens[i] for i in keep]
print("top-p 0.9 candidates at temperature 1.0:", nucleus(probs(logits, 1.0), 0.9))
rng = np.random.default_rng(0)
for t in [0.3, 1.5]:
    samples = [tokens[rng.choice(len(tokens), p=probs(logits, t))] for _ in range(12)]
    print(f"12 samples at temperature {t}:", " ".join(samples))
```

```text
temperature 0.3: tomorrow 0.76, today 0.14, soon 0.07, on 0.01 | 'banana' 0.000
temperature 1.0: tomorrow 0.35, today 0.21, soon 0.17, on 0.11 | 'banana' 0.002
temperature 1.5: tomorrow 0.27, today 0.19, soon 0.17, on 0.12 | 'banana' 0.009
top-p 0.9 candidates at temperature 1.0: ['tomorrow', 'today', 'soon', 'on', 'late', 'Monday']
12 samples at temperature 0.3: tomorrow tomorrow tomorrow tomorrow today soon tomorrow tomorrow tomorrow soon today tomorrow
12 samples at temperature 1.5: Monday tomorrow on tomorrow Monday soon today today tomorrow tomorrow on on
```

At low temperature the model almost always says "tomorrow"; at high temperature it spreads out over many more options ("Monday", "on", "soon"), and implausible tokens gain probability too ("banana" rises from 0.000 to 0.009). Top-p cuts off the long tail of implausible tokens ("banana") while keeping variety. For extraction, classification and factual answers, use low temperature; for brainstorming or creative writing, higher. Even at temperature 0, outputs can vary slightly between runs on some platforms.

## Writing effective prompts

- **Be clear and specific**: the task, the audience, the format, constraints ("answer in 3 bullet points, in Russian").
- **Give context**: relevant documents, definitions, the user's situation.
- **Show examples** (few-shot): a couple of input/output pairs, including tricky cases.
- **Structure**: separate instructions, context and input clearly (for example with XML-style tags or headings).
- **Ask for a structured output** (JSON with a schema) when software will read it, and validate it.
- **Let the model think** for complex tasks (ask it to reason step by step before answering, or use models with built-in reasoning).
- **Iterate with a test set**: prompts are code; evaluate changes on real examples (lesson 5.3).

## Limits and risks

LLMs can **hallucinate** (state false things fluently), especially about specific facts, numbers, citations and recent events; their knowledge has a cut-off date; they're sensitive to prompt wording; they can be manipulated by **prompt injection** (instructions hidden in documents or user input); and they cost money and time per token. Ground answers in retrieved documents (lesson 5.2), validate outputs, keep humans in the loop for consequential decisions, and never give them more access than needed.

## Common mistakes

- **Vague prompts** ("summarise this") without audience or format.
- **High temperature for factual tasks.**
- **Trusting outputs without checks**, especially numbers and citations.
- **Passing untrusted text** into prompts that control tools, without defences.
- **No evaluation set** when changing prompts or models.

## Try it

Rewrite the prompt "Classify this ticket" into an effective one for an LLM that routes support tickets.

Possible answer: "You route customer support tickets for an online shop. Categories: billing (charges, refunds, invoices), delivery (shipping, tracking, missing parcels), technical (app or website errors), account (login, password, profile, deletion). If a ticket fits several, choose the one the customer most needs resolved first; if none fits, use 'other'. Reply with JSON only: {\"category\": ..., \"confidence\": \"high\" | \"low\"}. Example: ticket \"charged twice for order 5521\" → {\"category\": \"billing\", \"confidence\": \"high\"}. Ticket to classify, between triple quotes: \"\"\"{text}\"\"\"". Run it at low temperature and evaluate on a labelled set.

## Summary

- LLMs are large decoder transformers, pretrained on next-token prediction and instruction-tuned to follow requests.
- Decoding settings (greedy, temperature, top-k, top-p) trade predictability for variety.
- Effective prompts are clear, contextual, structured, example-driven and evaluated; outputs need grounding, validation and safeguards.

## Key terms

- **Large language model (LLM):** A very large transformer language model.
- **Instruction tuning:** Fine-tuning a model to follow instructions.
- **Temperature:** A setting controlling randomness in sampling.
- **Top-p (nucleus) sampling:** Sampling from the smallest set of tokens covering probability p.
- **Hallucination:** Fluent but false or unsupported output.
- **Prompt injection:** Malicious instructions hidden in input text.
