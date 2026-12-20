---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Design an LLM feature end to end
  - Show the course outcomes in a final quiz
skills: [llm-application-building, retrieval-augmented-generation, llm-evaluation-safety]
sources:
  - title: "Anthropic: Building effective agents"
    url: https://www.anthropic.com/engineering/building-effective-agents
  - title: "OWASP Top 10 for LLM Applications"
    url: https://genai.owasp.org/llm-top-10/
---

## You've reached the end

You can now build LLM features properly: choose models and understand tokens and sampling, call APIs with streaming and retries, write versioned prompts, get validated structured output, run tool loops, manage conversation context, build and measure RAG, design agents and MCP integrations, handle images, documents and speech, evaluate, defend against prompt injection, apply guardrails and privacy, and run the result in production at a sensible cost. The final quiz checks the ideas; the capstone asks you to ship a complete application.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Foundations | Explain tokens, context and sampling; call APIs safely; write and version prompts |
| 2. Reliable outputs and tools | Validate structured output; run tool loops with permissions; manage history and memory |
| 3. RAG | Embed and search; chunk, retrieve and cite; improve and measure retrieval |
| 4. Agents and integrations | Choose workflows or agents with limits; build MCP servers; use images, PDFs and speech |
| 5. Quality and safety | Build evals in CI; defend against injection with the OWASP list; add guardrails and protect data |
| 6. Production | Cut cost and latency with routing and caching; deploy, observe and roll out safely |

## Design an end-to-end feature

Before the quiz, sketch a design for "an assistant that answers students' questions about course rules and can book office hours":

- **Data**: course rules indexed for hybrid search, chunked by section with permissions.
- **Model**: a mid-size model with structured output for bookings; a small model routes questions.
- **Tools**: `find_office_hours` (read-only), `book_office_hours` (confirmation required, checks the student's identity).
- **Prompts**: a versioned system prompt with rules, citations and an "I don't know" path.
- **Safety**: injection screening of documents, escaped output, PII redaction in logs, disclosure that it's an AI.
- **Quality**: an eval set with rules questions, unanswerable questions, injection attempts and booking flows, run in CI.
- **Operations**: rate limits, prompt caching, tracing, cost and feedback dashboards, fallback model, gradual rollout.

## Where to go next

- **Courses here:** Machine Learning Foundations and Deep Learning (how models are trained), MLOps (when published), Web APIs with FastAPI, System Design, Cloud Security.
- **Practice:** build one assistant for a real use case you know (your shop, school, community), measure it, and write up what you learned.
- **Keep current:** follow providers' changelogs and model deprecation notices; the patterns in this course change slower than the models.

## Key terms

- **RAG:** Retrieval-augmented generation.
- **Tool use:** Models requesting your code to run functions.
- **Eval:** Automated test of model behaviour.
- **Prompt injection:** Inputs that hijack model instructions.
- **Prompt caching:** Cheaper reuse of a stable prompt prefix.
