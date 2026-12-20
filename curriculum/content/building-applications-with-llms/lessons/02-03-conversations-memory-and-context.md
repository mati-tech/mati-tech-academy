---
title: Conversations, memory and context
module: 2
position: 3
minutes: 30
objectives:
  - Keep conversation state within the context window
  - Summarise and trim long histories
  - Add long-term memory responsibly
skills: [llm-application-building]
sources:
  - title: "Anthropic: Context windows"
    url: https://docs.claude.com/en/docs/build-with-claude/context-windows
  - title: "OpenAI: Conversation state"
    url: https://platform.openai.com/docs/guides/conversation-state
  - title: "GDPR: Right to erasure (Article 17)"
    url: https://gdpr-info.eu/art-17-gdpr/
---

## Why this matters

Chat feels like the model remembers, but the API is stateless: your application stores the conversation and resends it on every turn. Long conversations grow until they're slow, expensive or exceed the context window. Deciding what to keep, summarise and remember is a core design task.

## Conversation state

Store messages in your database per conversation (user id, conversation id, role, content, tokens, timestamp). On each turn: load history, append the new user message, call the model, store the reply. Some providers offer server-side conversation state; you still need your own records for support, analytics and deletion.

## Managing a growing history

Strategies, often combined:

1. **Sliding window**: keep the system prompt and the last N turns or tokens.
2. **Summarise older turns**: replace them with a short summary written by the model.
3. **Retrieve relevant old messages** with search (module 3) instead of sending all.
4. **Compact tool results**: keep only the key facts from large outputs.
5. **Start a new conversation** with a summary when the topic changes.

```python
def tokens(text):
    return len(text) // 4 + 1                      # rough estimate

def build_context(system, history, budget, summarise):
    """Keep the newest messages that fit in the budget; summarise the rest."""
    kept, used = [], tokens(system)
    for msg in reversed(history):
        cost = tokens(msg["content"])
        if used + cost > budget:
            break
        kept.insert(0, msg)
        used += cost
    older = history[: len(history) - len(kept)]
    if older:
        summary = summarise(older)
        kept.insert(0, {"role": "user", "content": f"Summary of earlier conversation: {summary}"})
        used += tokens(summary)
    return kept, used

history = []
for i in range(1, 11):
    history.append({"role": "user", "content": f"Question {i} about my bike order, with some details " * 3})
    history.append({"role": "assistant", "content": f"Answer {i} with helpful information for the customer " * 3})

fake_summary = lambda msgs: f"{len(msgs)} earlier messages: customer asked about order 4821 delivery and returns."
context, used = build_context("You are a bike shop assistant.", history, budget=600, summarise=fake_summary)
print(f"history: {len(history)} messages, ~{sum(tokens(m['content']) for m in history)} tokens")
print(f"sent:    {len(context)} messages, ~{used} tokens")
print(context[0]["content"])
```

```text
history: 20 messages, ~772 tokens
sent:    16 messages, ~607 tokens
Summary of earlier conversation: 5 earlier messages: customer asked about order 4821 delivery and returns.
```

The summary pushed the total slightly over the 600-token budget: in real code, reserve room for it (for example budget minus 100 tokens) before filling the window with recent messages. Some APIs also offer automatic **context editing or compaction** features; check your provider. Whatever you use, keep the system prompt and the current task intact.

## Long-term memory

"Memory" across conversations means storing facts about a user (preferences, past orders, goals) and adding the relevant ones to future prompts:

- **What to store**: stable, useful facts the user would expect you to remember ("prefers replies in Russian", "rides a gravel bike"), ideally extracted with a structured prompt and confirmed.
- **What not to store**: sensitive data without consent (health, finances, documents), one-off details, guesses about the user.
- **Retrieval**: load a small profile plus the facts relevant to the current question.
- **Control**: let users see, edit and delete what's remembered; honour deletion requests (GDPR Article 17 and similar laws, including Russia's 152-FZ on personal data).

## Context engineering

The quality of an answer depends on what's in the context: instructions, relevant data, history, tool results. Too little and the model guesses; too much irrelevant material and it gets distracted and costs more. Design what goes in deliberately for each request type.

## Common mistakes

- **Sending the entire history forever.**
- **Silently dropping the system prompt** when trimming.
- **Remembering sensitive information** without consent or a way to delete it.
- **No per-conversation token tracking.**

## Try it

A tutoring chatbot's conversations reach 200 turns. Design a context strategy and decide what long-term memory it should keep about each student.

Possible answer: keep the system prompt, the last ~20 turns, a running summary of earlier turns updated every 20 turns, and retrieve earlier exchanges about the current topic; long-term memory: course and level, preferred language, topics mastered and struggled with, learning goals, with a "what I remember about you" page where students can edit or delete it; nothing like grades from other systems or personal problems unless the student explicitly asks.

## Summary

- The application stores conversations and resends them; the model doesn't remember between calls.
- Use sliding windows, summaries, retrieval and compact tool results to stay within budget.
- Long-term memory stores stable, consented facts; users must be able to see and delete them.

## Key terms

- **Stateless API:** Each request is independent.
- **Sliding window:** Keeping only recent messages.
- **Summarisation:** Replacing old turns with a short summary.
- **Long-term memory:** Facts stored across conversations.
- **Context engineering:** Choosing what goes into each request.
