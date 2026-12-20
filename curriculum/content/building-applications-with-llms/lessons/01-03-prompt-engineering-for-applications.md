---
title: Prompt engineering for applications
module: 1
position: 3
minutes: 30
objectives:
  - Write clear system prompts with context and constraints
  - Use examples and delimiters to shape output
  - Manage prompts as versioned templates
skills: [llm-application-building]
sources:
  - title: "Anthropic: Prompt engineering overview"
    url: https://docs.claude.com/en/docs/build-with-claude/prompt-engineering/overview
  - title: "OpenAI: Prompt engineering guide"
    url: https://platform.openai.com/docs/guides/prompt-engineering
  - title: "Google: Prompt design strategies"
    url: https://ai.google.dev/gemini-api/docs/prompting-strategies
---

## Why this matters

In an application, a prompt is code: it runs thousands of times, on inputs you didn't see, and its output feeds other code. A prompt that works once in a chat window often fails in production. Clear, structured, tested prompts make features reliable and cheaper.

## A good system prompt

Write it like a briefing for a smart new colleague who knows nothing about your company:

1. **Role and goal**: "You answer customer questions for Velo Shop, a bicycle shop in Kazan."
2. **Context**: products, policies, audience, tone.
3. **Task and steps**: what to do with each input.
4. **Constraints**: what not to do, what to do when unsure ("If the answer isn't in the policy, say you'll pass the question to staff").
5. **Output format**: length, structure, language, JSON shape.

Be specific and explain *why* a rule exists; models follow reasons better than bare commands. Positive instructions ("answer in two sentences") work better than lists of prohibitions.

## Delimiters and structure

Separate instructions from data so the model knows which is which (this also helps against prompt injection, lesson 5.2):

```text
Summarise the customer email inside <email> tags for a support agent.
Output: one sentence describing the problem, then a bullet list of requested actions.

<email>
{email_text}
</email>
```

XML-style tags, Markdown headings or triple quotes all work. Put long documents first and the question at the end for long-context tasks.

## Examples (few-shot prompting)

Showing 2–5 input/output **examples** is often the fastest way to get the format and judgement you want. Make examples varied and representative, including edge cases, and keep them consistent with your instructions.

## Asking the model to think

For multi-step problems, let the model reason before answering (built-in "thinking" modes, or ask it to reason inside `<thinking>` tags and put the final answer in `<answer>` tags so your code can extract it). For simple tasks this only adds cost.

## Templates and versions

Store prompts as templates with named variables, in files under version control, not as strings scattered through the code:

```python
from string import Template
from pathlib import Path
import hashlib, tempfile

prompts = Path(tempfile.mkdtemp())
(prompts / "classify_ticket.v2.txt").write_text(
    "Classify the support ticket inside <ticket> tags into exactly one category: "
    "$categories.\nReply with only the category name.\n\n<ticket>\n$ticket\n</ticket>\n")

def render(name, **values):
    text = (prompts / name).read_text()
    version = hashlib.sha256(text.encode()).hexdigest()[:8]     # log this with every call
    return Template(text).substitute(**values), version

prompt, version = render("classify_ticket.v2.txt",
                         categories="billing, delivery, repair, other",
                         ticket="My order #4821 still hasn't arrived after 10 days.")
print(prompt)
print("prompt version:", version)
```

```text
Classify the support ticket inside <ticket> tags into exactly one category: billing, delivery, repair, other.
Reply with only the category name.

<ticket>
My order #4821 still hasn't arrived after 10 days.
</ticket>

prompt version: dad047dd
```

Logging the prompt version with each request lets you link quality changes to prompt changes, and evaluation sets (lesson 5.1) let you test a new version before releasing it.

## Iterating

1. Collect 20–50 realistic inputs, including hard ones.
2. Run the prompt on all of them; read the outputs.
3. Fix the most common failure (clarify an instruction, add an example), rerun everything.
4. Stop when the evaluation passes; record the version.

Most providers have prompt-improvement tools and playgrounds; use them for drafts, then test properly.

## Common mistakes

- **Vague prompts** ("be helpful") with no context or format.
- **Mixing instructions and user data** without delimiters.
- **Testing on one example** and shipping.
- **Prompts hard-coded everywhere** with no versions.

## Try it

Write a system prompt for an assistant that drafts polite replies to restaurant reviews (positive and negative) in the reviewer's language, never promises refunds, and keeps replies under 80 words. Add two examples.

Possible answer: role and goal ("You write replies on behalf of Café Ladoga's manager"), context (opening hours, the manager's name, tone: warm, professional), rules with reasons (no refund promises because refunds need manager approval; invite the guest to email the manager instead), format (same language as the review, under 80 words, no emojis), then one example for a 5-star review and one for a 2-star complaint about slow service.

## Summary

- System prompts need role, context, task, constraints with reasons, and an output format.
- Separate data with delimiters, use varied examples, and allow reasoning for hard tasks.
- Keep prompts as versioned templates, log the version, and iterate against a test set.

## Key terms

- **System prompt:** Persistent instructions for a model.
- **Few-shot prompting:** Including examples in the prompt.
- **Delimiter:** Marker separating instructions from data.
- **Prompt template:** A prompt with variables filled in at run time.
- **Prompt version:** An identifier of the exact prompt used.
