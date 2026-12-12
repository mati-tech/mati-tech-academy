---
title: Serverless and API security
module: 4
position: 2
minutes: 30
objectives:
  - Apply least privilege and secure configuration to serverless functions
  - Protect APIs against the OWASP API Security Top 10
  - Secure event sources and function dependencies
skills: [cloud-security-posture]
sources:
  - title: "OWASP API Security Top 10 (2023)"
    url: https://owasp.org/API-Security/editions/2023/en/0x11-t10/
  - title: "AWS Lambda: Security in Lambda"
    url: https://docs.aws.amazon.com/lambda/latest/dg/lambda-security.html
  - title: "OWASP Serverless Top 10"
    url: https://owasp.org/www-project-serverless-top-10/
---

## Why this matters

Serverless removes server patching, but not security: functions still run your code with cloud permissions, receive input from many event sources, and depend on third-party packages. APIs are how most modern applications are attacked; broken authorisation in an API can expose every customer's data with a simple change of ID in a URL.

## Securing functions

- **One role per function, least privilege:** a function that writes thumbnails needs `s3:PutObject` on one prefix, not `s3:*`. Over-privileged function roles are a top serverless risk.
- **Secrets** from the secrets manager at runtime, not plain environment variables (or at least encrypted environment variables with restricted key access).
- **Input from every event source is untrusted:** HTTP requests, but also queue messages, file names in storage events, email contents, database stream records. Validate types, sizes and formats.
- **Dependencies:** scan and update packages; keep deployment packages minimal; use layers carefully (they're shared code).
- **Resource limits:** timeouts, memory and **concurrency limits** to contain denial-of-wallet attacks (an attacker driving up invocations and your bill).
- **Function URLs and triggers:** don't expose functions publicly without authentication; restrict who can invoke them with resource policies.
- **Network:** run in a VPC only when it needs private resources; control egress.
- **Logging and tracing** without logging secrets or personal data.

## The OWASP API Security Top 10 (2023)

| Risk | Example | Defence |
| --- | --- | --- |
| **API1 Broken object-level authorisation (BOLA)** | `GET /orders/1043` returns someone else's order | Check ownership on every object access in the service |
| **API2 Broken authentication** | Weak tokens, no rate limit on login | Standard OIDC/OAuth, MFA, rate limits |
| **API3 Broken object property-level authorisation** | Client can update `role` or see `password_hash` fields | Explicit response schemas; allow-list writable fields |
| **API4 Unrestricted resource consumption** | Huge page sizes, unlimited uploads | Limits on size, pagination, rate and cost |
| **API5 Broken function-level authorisation** | Normal user calls `/admin/users` | Role checks on every endpoint |
| **API6 Unrestricted access to sensitive business flows** | Bots buying all tickets | Bot protection, business rate limits |
| **API7 Server-side request forgery** | API fetches a user-supplied URL → metadata service | Allow-list destinations, block internal addresses, IMDSv2 |
| **API8 Security misconfiguration** | Verbose errors, permissive CORS | Hardened defaults, reviewed configuration |
| **API9 Improper inventory management** | Forgotten v1 API without new protections | API inventory, retire old versions |
| **API10 Unsafe consumption of APIs** | Trusting data from third-party APIs | Validate external data, TLS, timeouts |

```python
# BOLA defence: check ownership of the object, not just that the user is logged in
def get_order(order_id: str, current_user) -> dict:
    order = db.fetch_order(order_id)
    if order is None or order["customer_id"] != current_user.id:
        raise NotFound()           # same response whether it doesn't exist or isn't theirs
    return serialize_order(order)  # explicit fields only
```

## API gateways help, but don't replace the code

API gateways and WAFs provide authentication (JWT validation), throttling, request validation and logging. But **object-level authorisation** (BOLA, the most common API flaw) can only be checked in the service that knows who owns what.

## Common mistakes

- **Function roles with `*` permissions.**
- **Trusting storage events or queue messages** as safe input.
- **Authorisation only "logged in or not"**, not per object.
- **No limits**, enabling denial-of-wallet and data scraping.

## Try it

1. A mobile app calls `GET /api/students/4471/grades`. Changing 4471 to 4472 shows another student's grades. Name the flaw and the fix.
2. A function processes files uploaded to a bucket and runs `os.system("convert " + filename)`. What's the risk?

Possible answers: 1. Broken object-level authorisation (API1): the API checks that the caller is logged in but not that the student record belongs to them (or that they're the student's teacher or parent). Fix: in the service, verify the relationship between the authenticated user and student 4471 on every request; return 404 otherwise; add tests and monitoring for enumeration. 2. Command injection: a crafted file name (for example containing `; curl …`) executes arbitrary commands with the function's role. Validate names, avoid the shell (use library calls or `subprocess.run([...])` with an argument list), and give the function least privilege.

## Summary

- Functions: least-privilege role per function, secrets from a manager, all event input untrusted, scanned dependencies, limits against denial-of-wallet, restricted invocation.
- APIs: know the OWASP API Top 10; above all, check object-level and function-level authorisation in the service.
- Gateways and WAFs add authentication, throttling and validation but not ownership checks.

## Key terms

- **BOLA:** Broken object-level authorisation, accessing others' objects by changing IDs.
- **Denial of wallet:** Attacks that drive up pay-per-use costs.
- **Event injection:** Malicious input arriving through non-HTTP event sources.
- **CORS:** Cross-origin resource sharing settings for browsers.
- **API inventory:** A list of all APIs and versions in use.
