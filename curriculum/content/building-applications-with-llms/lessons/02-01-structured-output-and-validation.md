---
title: Structured output and validation
module: 2
position: 1
minutes: 30
objectives:
  - Request JSON that matches a schema
  - Validate output with Pydantic and retry on failure
  - Choose between structured outputs and free text
skills: [llm-application-building]
sources:
  - title: "Anthropic: Structured outputs"
    url: https://docs.claude.com/en/docs/build-with-claude/structured-outputs
  - title: "OpenAI: Structured outputs"
    url: https://platform.openai.com/docs/guides/structured-outputs
  - title: "Pydantic documentation"
    url: https://docs.pydantic.dev/latest/
---

## Why this matters

Most LLM features don't show text to a person; they pass data to code: a category, extracted fields, a decision. Code needs exact formats. "Usually valid JSON" is not good enough when one malformed answer crashes a pipeline or writes nonsense to a database.

## Ways to get structure

| Method | Reliability | Notes |
| --- | --- | --- |
| Ask for JSON in the prompt | Good, not guaranteed | Works with any model; validate and retry |
| **Structured outputs / JSON schema mode** | Output is constrained to your schema | Supported by major APIs; still validate business rules |
| **Tool calling** with a schema | High | Define a "tool" whose input schema is your data shape (next lesson) |
| Prefill / format examples | Medium | Start the answer with `{` or show examples |

Even with schema-constrained output, the *content* can be wrong (a made-up date, a total that doesn't add up), so validation of meaning stays your job.

## Define the shape once with Pydantic

```python
from datetime import date
from decimal import Decimal
from pydantic import BaseModel, Field, ValidationError, field_validator
import json

class Invoice(BaseModel):
    invoice_number: str = Field(pattern=r"^INV-\d{4,}$")
    issue_date: date
    total: Decimal = Field(gt=0)
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    line_items: list[str] = []

    @field_validator("issue_date")
    @classmethod
    def not_in_future(cls, v):
        if v > date(2026, 12, 31):
            raise ValueError("issue date is in the future")
        return v

schema = Invoice.model_json_schema()             # send this to the API as the required schema
print(sorted(schema["properties"]))

replies = [                                       # pretend model outputs
    '{"invoice_number": "INV-20931", "issue_date": "2026-11-03", "total": "1250.00", "currency": "RUB"}',
    '{"invoice_number": "20931", "issue_date": "2026-11-03", "total": -5, "currency": "rub"}',
    'Sure! Here is the JSON: {"invoice_number": ...',
]
for raw in replies:
    try:
        inv = Invoice.model_validate_json(raw)
        print("valid:", inv.invoice_number, inv.total, inv.currency)
    except ValidationError as err:
        print("invalid:", [e["loc"][0] if e["loc"] else "json" for e in err.errors()])
```

```text
['currency', 'invoice_number', 'issue_date', 'line_items', 'total']
valid: INV-20931 1250.00 RUB
invalid: ['invoice_number', 'total', 'currency']
invalid: ['json']
```

The same model gives you the JSON schema for the API, validation, type conversion (`"1250.00"` → `Decimal`) and clear error messages.

## Validate and retry

When validation fails, send the errors back and ask for a corrected answer, with a limit:

```text
for attempt in range(3):
    raw = call_model(messages)
    try:
        return Invoice.model_validate_json(raw)
    except ValidationError as err:
        messages += [{"role": "assistant", "content": raw},
                     {"role": "user", "content": f"That JSON was invalid: {err}. Reply with corrected JSON only."}]
raise ExtractionFailed(...)          # send to a human review queue
```

Libraries such as **Instructor** or **PydanticAI** wrap this pattern. Track the failure rate: if it's high, improve the prompt or the model rather than relying on retries.

## Designing schemas for models

- Use **descriptive field names and descriptions**; the model reads them.
- Use **enums** for categories (`Literal["billing", "delivery", "repair", "other"]`).
- Allow **null/unknown** values for information that may be missing, so the model doesn't invent it.
- Keep nesting shallow; split very large extractions into steps.
- Add a short **evidence** or `quote` field for extracted facts to make checking easier.

## When free text is better

Answers shown to people (explanations, emails, chat) are usually better as text or Markdown. A common pattern combines both: a structured object with a `reply` text field plus metadata (`category`, `needs_human: bool`).

## Common mistakes

- **Parsing JSON with string slicing** instead of a proper parser.
- **Trusting schema-valid content** without business-rule checks.
- **Unlimited retries.**
- **Forcing the model to fill every field** when the data isn't there.

## Try it

Define a Pydantic model for extracting a job posting (title, company, city or remote, salary range optional, required skills as a list, seniority as an enum). Which fields should allow null and why?

Possible answer: `title: str`, `company: str`, `location: str | None`, `remote: bool`, `salary_min: int | None`, `salary_max: int | None`, `currency: str | None`, `skills: list[str]`, `seniority: Literal["junior", "middle", "senior", "lead", "unknown"]`. Salary, currency and location allow null (often missing; forcing them invites invented values), and seniority has an explicit "unknown".

## Summary

- Code needs exact formats: use schema-constrained output or tool calling where available.
- Define shapes once with Pydantic for schemas, parsing and validation; check business rules too.
- Retry with error feedback a limited number of times, allow unknown values, and use text where people read the output.

## Key terms

- **Structured output:** Model output constrained to a format or schema.
- **JSON Schema:** A standard way to describe JSON structure.
- **Pydantic:** Python library for data validation with type hints.
- **Validation:** Checking data against rules.
- **Enum:** A fixed set of allowed values.
