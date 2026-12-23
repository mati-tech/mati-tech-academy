---
title: Sensitive data, logging and privacy
module: 4
position: 3
minutes: 30
objectives:
  - Classify and minimise sensitive data
  - Log securely without leaking data
  - Meet privacy requirements
skills: [application-security]
sources:
  - title: "OWASP Logging Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html
  - title: "GDPR: Article 25, data protection by design and by default"
    url: https://gdpr-info.eu/art-25-gdpr/
  - title: "OWASP User Privacy Protection Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/User_Privacy_Protection_Cheat_Sheet.html
---

## Why this matters

Data you don't have can't leak. Many breaches expose data that the company didn't need to keep, or that ended up in logs, analytics tools or backups nobody thought about. At the same time, **security logging** is essential to detect and investigate attacks (A09 in the Top 10). The skill is logging the right events without logging the sensitive data.

## Classify and minimise

- **Classify** data: public, internal, confidential, restricted (personal data, health, payment, credentials).
- **Minimise**: collect only what's needed, keep it only as long as needed (retention periods with automatic deletion), and restrict who can access it.
- **Pseudonymise or tokenise** where possible (analytics on user IDs, not emails; payment card data handled by a PCI-compliant provider that returns a token).
- **Mask** in user interfaces (`**** **** **** 4242`, `a***@example.com`).
- Remember copies: backups, data warehouses, caches, search indexes, exports, test databases (never copy production personal data to test without anonymisation).

## Privacy law in brief

Regulations such as the EU **GDPR**, Russia's **152-FZ** (personal data, including localisation requirements for Russian citizens' data), Kazakhstan's and other national laws, and sector rules (PCI DSS for payment cards, HIPAA for US health data) require a lawful basis for processing, purpose limitation, minimisation, security measures, breach notification within short deadlines, and user rights (access, correction, deletion). GDPR Article 25 makes **privacy by design and by default** a legal duty. Involve your privacy or legal team; as a developer, build features that make compliance possible (deletion, export, consent records, retention jobs).

## What to log

Log **security-relevant events** with enough context to investigate:

- authentication successes and failures, MFA changes, password resets;
- authorisation failures (access denied), admin actions, permission changes;
- input validation failures that look like attacks, rate-limit triggers;
- changes to sensitive data (who changed what, when);
- application errors and security component failures.

Include timestamp (UTC), event type, user or service ID, source IP, request ID, outcome; use **structured logs** (JSON) sent to a central system with restricted access and tamper protection.

## What not to log

Passwords (even wrong ones: they're often the right password for another account or a typo), session IDs and tokens, API keys, full card numbers, passport numbers, health details, and generally full request bodies. Redact at the source:

```python
import json, logging, re, sys

SENSITIVE_KEYS = {"password", "token", "authorization", "card_number", "passport", "secret"}
EMAIL = re.compile(r"([A-Za-z0-9._%+-])[A-Za-z0-9._%+-]*(@[A-Za-z0-9.-]+)")
CARD = re.compile(r"\b(?:\d[ -]?){12,15}(\d{4})\b")

def scrub(value):
    if isinstance(value, dict):
        return {k: ("[REDACTED]" if k.lower() in SENSITIVE_KEYS else scrub(v)) for k, v in value.items()}
    if isinstance(value, str):
        value = CARD.sub(r"[CARD ****\1]", value)
        value = EMAIL.sub(r"\1***\2", value)
        return value.replace("\n", "\\n").replace("\r", "\\r")      # prevent log injection
    return value

class JsonFormatter(logging.Formatter):
    def format(self, record):
        event = {"level": record.levelname, "event": record.getMessage(), **scrub(getattr(record, "ctx", {}))}
        return json.dumps(event, ensure_ascii=False)

log = logging.getLogger("security")
handler = logging.StreamHandler(sys.stdout); handler.setFormatter(JsonFormatter())
log.addHandler(handler); log.setLevel(logging.INFO)

log.warning("login_failed", extra={"ctx": {"user": "anna.petrova@example.com", "ip": "203.0.113.7",
            "password": "Zima2026!", "request_id": "r-81f2"}})
log.info("payment_attempt", extra={"ctx": {"user_id": 42, "note": "card 4111 1111 1111 1111 declined",
         "authorization": "Bearer eyJhbGciOi..."}})
log.warning("validation_failed", extra={"ctx": {"field": "name", "value": "x\n{\"event\": \"admin_login_ok\"}"}})
```

```text
{"level": "WARNING", "event": "login_failed", "user": "a***@example.com", "ip": "203.0.113.7", "password": "[REDACTED]", "request_id": "r-81f2"}
{"level": "INFO", "event": "payment_attempt", "user_id": 42, "note": "card [CARD ****1111] declined", "authorization": "[REDACTED]"}
{"level": "WARNING", "event": "validation_failed", "field": "name", "value": "x\\n{\"event\": \"admin_login_ok\"}"}
```

The password and bearer token never reach the log, the email and card number are masked, and the newline in the last value is escaped, so an attacker can't forge a fake log line. Scrub centrally (a logging filter or formatter) so individual developers don't have to remember.

## Protecting logs

Logs are sensitive data themselves: restrict access, encrypt in transit and at rest, set retention periods, and protect integrity (append-only storage, forwarding to a SIEM). Monitor them: alert on bursts of failed logins, access-denied spikes and admin actions at unusual times (see the Security Operations course).

## Common mistakes

- **Logging full requests** including passwords and tokens.
- **No security events logged**, so attacks go unnoticed.
- **Production personal data in test environments.**
- **Keeping data forever** "in case it's useful".
- **Analytics and error-tracking tools** receiving personal data without review.

## Try it

An online school's support team wants all customer chat transcripts stored forever and searchable by everyone in the company. What would you propose?

Possible answer: define the purpose (resolving support issues, quality review) and a retention period (for example 12 months, then automatic deletion or anonymisation); restrict access to the support team by role, with audit logs of who searched what; mask payment and identity numbers automatically in transcripts; exclude transcripts from analytics unless pseudonymised; inform users in the privacy notice; support deletion requests; and confirm the legal basis and data location requirements (GDPR, 152-FZ) with the privacy team.

## Summary

- Classify data and minimise collection, retention, copies and access; pseudonymise and mask where possible.
- Privacy laws (GDPR, 152-FZ and others) require privacy by design: build deletion, export, retention and consent into features.
- Log security events in structured, protected logs, and scrub secrets and personal data centrally, escaping newlines.

## Key terms

- **Data minimisation:** Collecting and keeping only what is necessary.
- **Pseudonymisation:** Replacing identifiers with tokens that need extra information to reverse.
- **Retention period:** How long data is kept before deletion.
- **Security logging:** Recording security-relevant events for detection and investigation.
- **Log injection:** Forging log entries through unescaped input.
- **Privacy by design:** Building privacy protections into systems from the start.
