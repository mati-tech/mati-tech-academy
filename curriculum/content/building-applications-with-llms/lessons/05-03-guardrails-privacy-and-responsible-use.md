---
title: Guardrails, privacy and responsible use
module: 5
position: 3
minutes: 25
objectives:
  - Filter inputs and outputs for harmful or private content
  - Protect personal data and follow regulations
  - Design honest, transparent AI features
skills: [llm-evaluation-safety]
sources:
  - title: "EU AI Act: Article 50 transparency obligations (guide)"
    url: https://artificialintelligenceact.eu/transparency-rules-article-50/
  - title: "NIST AI Risk Management Framework"
    url: https://www.nist.gov/itl/ai-risk-management-framework
  - title: "Federal Law 152-FZ on Personal Data (Russia)"
    url: https://www.consultant.ru/document/cons_doc_LAW_61801/
---

## Why this matters

An LLM feature speaks for your company. It can say something harmful, leak a customer's details, give risky advice or mislead users about who they're talking to. Guardrails, privacy practices and honest design protect users, your organisation and your ability to keep the feature running.

## Guardrails

Guardrails are checks around the model:

| Stage | Examples |
| --- | --- |
| **Before** (input) | Topic filters (only questions about our products), abuse and injection detection, size limits, PII detection |
| **During** | System prompt rules, restricted tools, retrieval limited to approved sources |
| **After** (output) | Moderation classifiers, checks for forbidden claims (medical, legal, financial promises), PII leakage, citation checks, format validation |
| **Fallbacks** | Safe default answers, hand-over to a human, "I can't help with that here" |

Providers offer moderation endpoints and built-in safety behaviour; frameworks (for example NeMo Guardrails, Guardrails AI) add configurable checks. Keep guardrails proportionate: too strict and the feature is useless; measure both false blocks and misses with evals.

## Personal data

LLM requests often contain personal data: names, emails, phone numbers, addresses, health or financial details.

- **Minimise**: send only what's needed; redact identifiers that the task doesn't need.
- **Know where data goes**: the provider's data retention and training policies, the processing region, business agreements (zero-retention options, data processing agreements).
- **Laws**: GDPR in the EU, Russia's 152-FZ (personal data of Russian citizens generally must be stored in Russia first; cross-border transfer rules apply), and sector rules (health, finance).
- **Logs**: logs and traces contain prompts too; protect, limit retention and redact them.
- **User rights**: access and deletion (lesson 2.3).

```python
import re

PATTERNS = {                                  # order matters: card numbers before phone numbers
    "CARD": r"\b\d(?:[ -]?\d){12,15}\b",
    "EMAIL": r"[\w.+-]+@[\w-]+\.[\w.]+",
    "PHONE": r"\+?\d[\d\s()-]{8,}\d",
}

def redact(text):
    found = {}
    for label, pattern in PATTERNS.items():
        matches = re.findall(pattern, text)
        for i, m in enumerate(matches, 1):
            token = f"[{label}_{i}]"
            found[token] = m
            text = text.replace(m, token)
    return text, found

message = ("Hi, I'm Dina. My card 4111 1111 1111 1111 was charged twice. "
           "Call me on +7 912 345-67-89 or write to dina.k@example.ru")
safe, mapping = redact(message)
print(safe)
print("kept locally:", list(mapping))
```

```text
Hi, I'm Dina. My card [CARD_1] was charged twice. Call me on [PHONE_1] or write to [EMAIL_1]
kept locally: ['[CARD_1]', '[EMAIL_1]', '[PHONE_1]']
```

The model sees placeholders; your code can restore values in the answer if needed. Regex catches common formats only; dedicated PII detection tools (for example Microsoft Presidio) are more thorough.

## Responsible, honest design

- **Disclose** that users are talking to an AI, especially in chat and voice; the EU AI Act requires this for systems interacting with people (Article 50, since August 2026), and label AI-generated content where required.
- **Don't overclaim**: show uncertainty, cite sources, and avoid presenting guesses as facts.
- **High-stakes decisions** (hiring, credit, medical, legal) need human decision-makers, fairness checks and often legal review; many are regulated as high-risk.
- **Accessibility and language**: test with real users, multiple languages and assistive technologies.
- **Feedback and redress**: let users report problems and reach a human.
- Use a framework such as the NIST AI Risk Management Framework to document risks and controls.

## Common mistakes

- **Sending raw personal data** when it isn't needed.
- **Forgetting that logs contain prompts.**
- **Hiding that an assistant is an AI.**
- **Automating high-stakes decisions** without human oversight.

## Try it

A clinic wants an assistant that answers questions about appointments and preparation for tests. List the guardrails and privacy measures you'd require.

Possible answer: answer only from approved clinic documents (RAG) and refuse diagnosis or treatment advice with a referral to a doctor; detect emergencies ("chest pain") and show emergency numbers immediately; redact or avoid sending health details not needed; use a provider with appropriate data agreements and storage location compliant with local law (152-FZ for Russian patients); short log retention with redaction; clear disclosure that it's an AI with a way to reach staff; output checks for medical claims; evals covering these cases.

## Summary

- Guardrails check inputs, behaviour and outputs, with safe fallbacks; measure false blocks and misses.
- Minimise and redact personal data, know the provider's data handling, protect logs, follow GDPR, 152-FZ and sector rules.
- Disclose AI use, avoid overclaiming, keep humans in high-stakes decisions, and offer feedback and redress.

## Key terms

- **Guardrail:** A check around model inputs or outputs.
- **Moderation:** Classifying content for harm.
- **PII:** Personally identifiable information.
- **Redaction:** Replacing sensitive data with placeholders.
- **Data minimisation:** Using only the data needed.
