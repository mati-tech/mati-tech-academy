---
title: Input validation and output encoding
module: 2
position: 1
minutes: 30
objectives:
  - Validate input with allow-lists
  - Encode output for its context
  - Canonicalise before checking
skills: [secure-coding-practices]
sources:
  - title: "OWASP Input Validation Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html
  - title: "Python docs: unicodedata.normalize"
    url: https://docs.python.org/3/library/unicodedata.html#unicodedata.normalize
  - title: "OWASP Cross Site Scripting Prevention Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html
---

## Why this matters

Most vulnerabilities come from data crossing a boundary and being interpreted as something it shouldn't be: text treated as SQL, a name treated as HTML, a file name treated as a path. Two complementary habits prevent most of them: **validate** data when it comes in, and **encode** it for its destination when it goes out.

## Validation: what's allowed?

- Validate on the **server**; browser checks are for usability only (attackers send requests directly).
- Prefer **allow-lists** (what is valid) over deny-lists (what is forbidden): attackers find what you forgot to block.
- Validate **type, length, range, format and business rules** (a quantity is an integer 1–100; a date isn't in the past).
- **Parse into types** at the boundary (value objects, Pydantic models), so inner code receives valid data.
- Reject invalid input with a clear error; don't try to "fix" it silently.

```python
import re, unicodedata
from datetime import date

USERNAME = re.compile(r"[a-z0-9_]{3,20}")

def parse_username(raw: str) -> str:
    v = unicodedata.normalize("NFKC", raw).strip().lower()     # canonicalise first
    if not USERNAME.fullmatch(v):
        raise ValueError("username: 3–20 characters, a–z, 0–9 or _")
    return v

def parse_quantity(raw: str) -> int:
    if not raw.isdigit():
        raise ValueError("quantity: whole number expected")
    q = int(raw)
    if not 1 <= q <= 100:
        raise ValueError("quantity: between 1 and 100")
    return q

def parse_booking_date(raw: str, today: date) -> date:
    d = date.fromisoformat(raw)
    if d < today:
        raise ValueError("date: can't book in the past")
    return d

tests = [(parse_username, "  Mati_Tech "), (parse_username, "ｍａｔｉ"), (parse_username, "admin'--"),
         (parse_quantity, "3"), (parse_quantity, "-1"), (parse_quantity, "1e9"),
         (lambda r: parse_booking_date(r, date(2026, 12, 23)), "2026-12-30"),
         (lambda r: parse_booking_date(r, date(2026, 12, 23)), "2026-12-01")]
for fn, raw in tests:
    try:
        print(f"{raw!r:16} -> {fn(raw)!r}")
    except ValueError as e:
        print(f"{raw!r:16} -> rejected ({e})")
```

```text
'  Mati_Tech '   -> 'mati_tech'
'ｍａｔｉ'           -> 'mati'
"admin'--"       -> rejected (username: 3–20 characters, a–z, 0–9 or _)
'3'              -> 3
'-1'             -> rejected (quantity: whole number expected)
'1e9'            -> rejected (quantity: whole number expected)
'2026-12-30'     -> datetime.date(2026, 12, 30)
'2026-12-01'     -> rejected (date: can't book in the past)
```

Note the second test: full-width Unicode letters "ｍａｔｉ" normalise (NFKC) to "mati". **Canonicalise before validating**, or attackers bypass checks with alternative encodings (Unicode look-alikes, URL encoding `%2e%2e%2f`, mixed case, overlong UTF-8).

## Validation isn't enough

Validation reduces risk, but it can't make all data safe: a valid surname can contain an apostrophe (O'Brien), a valid comment can contain `<`, and a valid search can contain SQL keywords. The real defence for each destination is to keep **data separate from code**:

| Destination | Safe approach |
|---|---|
| SQL | Parameterised queries (lesson 2.2) |
| Shell | Avoid the shell; pass argument lists (lesson 2.2) |
| HTML | Context-aware output encoding, templating with auto-escaping (lesson 2.3) |
| URLs | URL-encode parameters (`urllib.parse.quote`) |
| JSON | A JSON serialiser, never string concatenation |
| File paths | Resolve and check against a base directory (lesson 5.1) |
| Logs | Encode newlines to prevent log injection |

## Output encoding

**Encoding** converts data so the destination interprets it as data, not syntax: in HTML, `<` becomes `&lt;`; in a URL, a space becomes `%20`. The right encoding depends on the **context** (HTML body, HTML attribute, JavaScript, CSS, URL), which is why templating engines with auto-escaping are safer than manual encoding.

## Common mistakes

- **Client-side validation only.**
- **Deny-lists** like "remove `<script>`" that miss `<img onerror=...>`.
- **Validating before decoding**, so encoded payloads pass.
- **Treating validation as sufficient** instead of parameterising and encoding.
- **Silently modifying input** in ways that create new attack strings.

## Try it

A "display name" field allows letters, spaces, hyphens and apostrophes in any language. How do you validate and safely display it?

Possible answer: normalise to NFKC, trim, limit length (for example 1–50 characters), allow-list Unicode categories for letters (`\p{L}`), combining marks, space, hyphen and apostrophe (with the `regex` module or a character category check), reject control characters; then store it as-is and always output it through auto-escaping templates (so an apostrophe or `<` can't break HTML), and parameterise any database query containing it.

## Summary

- Validate on the server with allow-lists, after canonicalising, and parse input into types at the boundary.
- Validation can't make all data safe; keep data separate from code with parameterisation and safe APIs.
- Encode output for its specific context, preferably with auto-escaping libraries.

## Key terms

- **Input validation:** Checking that input meets expected rules.
- **Allow-list:** A definition of what is permitted.
- **Canonicalisation:** Converting data to a standard form before checking.
- **Output encoding:** Transforming data so a destination treats it as data.
- **Context:** Where output is placed (HTML, attribute, URL, SQL) and its parsing rules.
