---
title: Secure development habits
module: 4
position: 3
minutes: 35
objectives:
  - Validate input with allowlists on the server
  - Apply least privilege and deny-by-default in application code
  - Keep secrets out of code and repositories
  - Manage dependencies and handle errors safely
  - Build security checks into everyday development work
skills: [application-security]
sources:
  - title: "OWASP Input Validation Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html
  - title: "OWASP Secrets Management Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html
  - title: "pip-audit (Python Packaging Authority)"
    url: https://pypi.org/project/pip-audit/
  - title: "GitHub Docs: About secret scanning"
    url: https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning
  - title: "OWASP Top 10:2025 A10: Mishandling of Exceptional Conditions"
    url: https://owasp.org/Top10/2025/
---

## Why this matters

Security can't be bolted on at the end by a separate team. Most vulnerabilities are introduced by ordinary developers doing ordinary work under time pressure, and most can be prevented by a handful of habits applied every day. This lesson collects them, so they become part of how you write code rather than an extra step.

## 1. Validate input with allowlists

All input from outside (forms, URLs, files, APIs, even other internal systems) is untrusted until checked. Validate it **on the server**: checks in the browser improve the user experience, but an attacker simply skips them.

Prefer an **allowlist** (describe exactly what **is** allowed) over a blocklist (try to list everything bad, and miss something):

```python
import re

USERNAME = re.compile(r"[a-z0-9_]{3,20}")        # allowlist: what IS allowed
SORT_COLUMNS = {"title", "price", "published"}    # fixed choices

def validate_signup(username: str, age: str, sort: str) -> list[str]:
    errors = []
    if not USERNAME.fullmatch(username):
        errors.append("Username: 3-20 characters, lowercase letters, digits or _")
    if not age.isdigit() or not 13 <= int(age) <= 120:
        errors.append("Age: a whole number from 13 to 120")
    if sort not in SORT_COLUMNS:
        errors.append("Sort: choose title, price or published")
    return errors

print(validate_signup("anna_k", "21", "price"))
print(validate_signup("anna'; DROP TABLE users;--", "-5", "price; DELETE"))
```

```text
[]
['Username: 3-20 characters, lowercase letters, digits or _', 'Age: a whole number from 13 to 120', 'Sort: choose title, price or published']
```

- Check **type, length, range and format**; use `fullmatch` so the whole value must match.
- For choices (sort columns, countries, roles), compare against a **fixed set**. This is also how to handle a user-chosen column name safely in SQL, where parameters can't be used (SQL course).
- Reject invalid input with a clear message; don't try to "clean" it into something valid.

Validation is a **layer**, not a replacement for parameters and output encoding: a perfectly valid name like `O'Brien` still contains a quote.

## 2. Least privilege and deny by default

- Every request handler checks **who** the user is and **whether** they may do this to **this** object, on the server (lesson 1.3). Make the safe path the default: a central check that denies unless a rule allows.
- The application's database account gets only the rights it needs (SQL course); the app's server account isn't root; cloud access keys have the narrowest permissions possible.
- Only collect and keep the data you need. Data you don't have can't leak.

## 3. Keep secrets out of code

Passwords, API keys, database URLs and encryption keys don't belong in source code, because code is copied, shared, pushed to Git and pasted into chats.

- Read secrets from **environment variables** or a **secrets manager** (cloud key vaults, HashiCorp Vault).
- Keep local `.env` files out of Git with `.gitignore`, and commit a `.env.example` with placeholder values instead.
- Turn on **secret scanning**: GitHub can detect many kinds of secrets in repositories and block pushes that contain them; tools like gitleaks do the same locally or in CI.

> [!WARNING]
> If a secret was ever committed, deleting it in a later commit isn't enough: it's still in the Git history and maybe in someone's clone. **Revoke or rotate the secret** (make a new key, disable the old one) first, then clean up.

## 4. Manage dependencies

A typical application runs far more code from libraries than its developers wrote. That's the supply chain (A03 of the Top 10):

- Use well-known, maintained packages from official registries; check the exact name before installing (attackers publish look-alike names).
- **Pin versions** (`requirements.txt`, `package-lock.json`) so builds are repeatable.
- **Scan for known vulnerabilities** regularly: `pip-audit` for Python, `npm audit` for JavaScript, or automated pull requests from tools like GitHub's Dependabot.
- Update often, in small steps, so each update is easy to test.
- Remove dependencies you no longer use.

## 5. Handle errors safely

Errors are where code takes unusual paths, and OWASP now lists mishandling them as its own category (A10). Two rules: **fail safe** (deny when in doubt) and **don't leak details**.

```python
def fraud_check(order_id: int) -> bool:
    raise TimeoutError("fraud service did not answer")   # simulate an outage

def approve_order_unsafe(order_id: int) -> bool:
    try:
        return fraud_check(order_id)
    except Exception:
        return True          # fails OPEN: any error approves the order

def approve_order_safe(order_id: int) -> bool:
    try:
        return fraud_check(order_id)
    except TimeoutError:
        print(f"LOG: fraud check timed out for order {order_id}; holding for manual review")
        return False         # fails SAFE: deny when in doubt

print("Unsafe:", approve_order_unsafe(1041))
print("Safe:  ", approve_order_safe(1041))
```

```text
Unsafe: True
LOG: fraud check timed out for order 1041; holding for manual review
Safe:   False
```

- Catch **specific** exceptions you know how to handle, not everything with a bare `except`.
- When a security check can't complete, the answer is **no**, and the event is **logged**.
- Show users a generic message ("Something went wrong, please try again"); keep stack traces and details in the server logs. Turn off debug mode in production.
- Use transactions so a failure halfway doesn't leave half-finished changes (SQL course).

## 6. Make security part of the workflow

| When | Habit |
| --- | --- |
| Planning a feature | Ask the four threat modeling questions; write "abuse cases" (how could this be misused?) next to user stories |
| Writing code | Use the framework's safe defaults (auto-escaping, ORM, CSRF protection); follow the OWASP cheat sheets |
| Code review | Reviewers check access control, input handling and secrets, not just whether it works |
| Continuous integration | Run tests, dependency scans, secret scans and static analysis tools on every push |
| Release | Production settings: debug off, secure headers (CSP, HSTS), HTTPS only, cookies `Secure` and `HttpOnly` |
| After release | Logging and alerts (lesson 3.4), patching, and a clear way for outsiders to report vulnerabilities |

## Try it

1. Extend `validate_signup` with an `email` field and a `country` field restricted to five country codes. Test it with three good and three bad inputs.
2. In one of your own projects, search for hard-coded passwords or keys (`grep -rn "password\|secret\|api_key" .`). Move any you find into environment variables.
3. Run `pip install pip-audit` and then `pip-audit` in a Python project of yours (or `npm audit` in a JavaScript one). What did it find?
4. Rewrite `approve_order_unsafe` from memory so it fails safe, logs the problem and catches only the exception it expects.
5. Write three abuse cases for a "share your homework with a classmate" feature.

## Summary

- Validate all input on the server with allowlists: type, length, range, format, fixed choices.
- Deny by default and give every component the least privilege it needs.
- Secrets go in environment variables or a secrets manager, never in Git; rotate any secret that leaks.
- Pin, scan and update dependencies.
- Fail safe, log errors, and show users generic messages.
- Build security into planning, coding, review, CI, release and operations.

## Key terms

- **Allowlist:** A definition of exactly what input is permitted; everything else is rejected.
- **Secret:** A credential such as a password, API key or encryption key.
- **Secret scanning:** Automatically detecting secrets in code and repositories.
- **Dependency:** A library or package your software uses.
- **Fail safe:** Denying an action when an error or uncertainty occurs.
- **Abuse case:** A description of how a feature could be misused by an attacker.
