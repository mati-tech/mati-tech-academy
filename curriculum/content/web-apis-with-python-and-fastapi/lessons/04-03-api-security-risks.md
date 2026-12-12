---
title: API security risks
module: 4
position: 3
minutes: 30
objectives:
  - Name and explain the OWASP API Security Top 10 (2023)
  - Recognise each risk in example code
  - Apply defences in FastAPI
  - Build a security checklist for API releases
skills: [api-security]
sources:
  - title: "OWASP API Security Top 10 (2023)"
    url: https://owasp.org/API-Security/editions/2023/en/0x11-t10/
  - title: "OWASP REST Security Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html
  - title: "OWASP Server-Side Request Forgery Prevention Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html
---

## Why this matters

APIs expose business logic and data directly, so attackers love them: no user interface gets in the way. The OWASP API Security Top 10 summarises what actually goes wrong in real APIs. Knowing the list turns vague "security" into concrete checks you can run on your own code.

## The OWASP API Security Top 10 (2023)

| # | Risk | Example | Defence |
| --- | --- | --- | --- |
| API1 | **Broken Object Level Authorization** | Changing an ID shows another user's data | Ownership checks on every object (lesson 4.2) |
| API2 | **Broken Authentication** | No rate limit on login; tokens never expire; weak password reset | Hashed passwords, short-lived tokens, rate limits, MFA (4.1, 4.2) |
| API3 | **Broken Object Property Level Authorization** | Users set `is_admin` in a PATCH (mass assignment), or responses include password hashes | Separate input and output models (2.2, 2.3) |
| API4 | **Unrestricted Resource Consumption** | `limit=1000000`, huge uploads, expensive searches without limits | Max page size, body limits, timeouts, rate limits |
| API5 | **Broken Function Level Authorization** | Ordinary users can call `DELETE /admin/users/5` | Role checks on routers and endpoints (4.2) |
| API6 | **Unrestricted Access to Sensitive Business Flows** | Bots buy all concert tickets or create thousands of accounts | Per-flow limits, bot detection, CAPTCHAs or verification where justified |
| API7 | **Server-Side Request Forgery (SSRF)** | "Import from URL" fetches `http://169.254.169.254/` (cloud metadata) | Allow-list destinations, block private ranges, no redirects to internal hosts |
| API8 | **Security Misconfiguration** | Debug mode on, verbose errors, default credentials, missing TLS, permissive CORS | Hardened configuration per environment, security headers, reviews |
| API9 | **Improper Inventory Management** | Old `/v1` endpoints or a forgotten staging API still running unpatched | API inventory, versioning policy, retire old versions (5.3) |
| API10 | **Unsafe Consumption of APIs** | Trusting data from a partner API without validation, following its redirects blindly | Validate third-party responses, timeouts, TLS checks (6.2) |

## Spotting them in code

```python
# Problem 1: mass assignment (API3)
@app.patch("/users/me")
def update_me(changes: dict, user: CurrentUser, session: SessionDep):
    for key, value in changes.items():
        setattr(user, key, value)          # the client can set role="admin"
    ...
```

Fix: accept a `UserUpdate` model with only `display_name` and `avatar_url`, and apply `model_dump(exclude_unset=True)`.

```python
# Problem 2: SSRF (API7)
@app.post("/import")
def import_from_url(url: str):
    data = httpx.get(url).text             # can reach internal services
    ...
```

Fix: only allow `https` URLs on an allow-list of hosts (or resolve the host and reject private, loopback and link-local addresses), disable redirects or re-check them, and set timeouts and size limits.

```python
# Problem 3: unrestricted consumption (API4)
@app.get("/search")
def search(q: str, limit: int = 100000):
    ...
```

Fix: `limit: Annotated[int, Query(ge=1, le=100)] = 20`, a maximum length for `q`, and rate limits.

## A release checklist

- [ ] Every endpoint with an ID checks ownership or permissions; lists are filtered.
- [ ] Admin functions require a role, tested with a non-admin user.
- [ ] Input models list exactly the allowed fields; output models exclude internal fields.
- [ ] Passwords are hashed; tokens expire; login and reset are rate-limited.
- [ ] Page sizes, body sizes, uploads and timeouts are limited.
- [ ] Debug off; errors don't leak internals; secrets come from the environment; HTTPS only.
- [ ] CORS lists exact origins.
- [ ] Outgoing requests validate destinations (no SSRF) and responses.
- [ ] Dependencies are up to date (`pip-audit`), and old API versions are inventoried or retired.
- [ ] Security-relevant events (logins, permission denials) are logged without logging secrets or tokens.

Automated tools help: dependency scanners (`pip-audit`, Dependabot), static analysis (`bandit`), and dynamic scanners pointed at a test environment. Only test systems you own or are authorised to test.

## Common mistakes

- **Relying on the front end** to hide buttons instead of enforcing rules in the API.
- **Logging full requests**, including passwords and tokens.
- **Forgetting old versions and test environments.**
- **Trusting partner APIs** completely.

## Try it

Name the OWASP API risk for each:

1. `GET /api/v1/users` (an old version) still returns email addresses although `/v2` removed them.
2. A reset-password endpoint accepts unlimited attempts at a 6-digit code.
3. `GET /invoices/{id}` returns any invoice to any logged-in user.

Possible answers: 1. API9 Improper Inventory Management (and API3 for the excessive data). 2. API2 Broken Authentication (and API4/API6: unrestricted attempts). 3. API1 Broken Object Level Authorization.

## Summary

- The OWASP API Top 10 lists the risks real APIs suffer most, led by broken object-level authorisation.
- Separate models, ownership and role checks, limits, safe configuration, SSRF protection and API inventory address most of them.
- Use a release checklist and automated scanners; test only with permission.

## Key terms

- **OWASP:** The Open Worldwide Application Security Project.
- **Mass assignment:** Clients setting fields they shouldn't via generic updates.
- **SSRF:** Making the server send requests to unintended, often internal, destinations.
- **Security misconfiguration:** Insecure settings such as debug mode or default credentials.
- **API inventory:** A maintained list of all APIs, versions and environments.
