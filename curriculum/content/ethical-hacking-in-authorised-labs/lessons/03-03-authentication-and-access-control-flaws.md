---
title: Authentication and access control flaws
module: 3
position: 3
minutes: 40
objectives:
  - Test login and session handling
  - Find broken access control
  - Explain fixes to developers
skills: [pentest-discovery-exploitation]
sources:
  - title: "OWASP Top 10 2021: A01 Broken access control"
    url: https://owasp.org/Top10/A01_2021-Broken_Access_Control/
  - title: "OWASP: Authentication cheat sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html
  - title: "OWASP API Security Top 10 (2023)"
    url: https://owasp.org/API-Security/editions/2023/en/0x11-t10/
---

## Why this matters

Broken access control is the number one risk in the OWASP Top 10 and the most common serious finding in real tests: a customer sees another customer's invoices by changing a number in the URL, a normal user reaches the admin API, a password reset link works for any account. These flaws are easy to exploit, hard for scanners to find, and often expose large amounts of data. Authentication weaknesses (weak passwords, no rate limits, predictable sessions) open the door in the first place.

## What to test

**Authentication:** password policy and breached-password checks; account lockout and rate limiting; multi-factor authentication and its bypasses (can you skip the MFA step by requesting the next page directly?); password reset (token randomness, expiry, does it reveal whether an account exists?); default credentials on admin interfaces.

**Sessions:** cookie flags (`HttpOnly`, `Secure`, `SameSite`); session IDs that change after login (prevents fixation); logout and timeout really invalidating the session server-side; JWTs (algorithm checks, expiry, secret strength).

**Access control:** test each function with each role and with no login: **horizontal** (other users' data: insecure direct object references, IDOR) and **vertical** (higher privileges: admin functions). Two accounts per role make this systematic; tools such as Burp's Autorize replay requests with another user's session.

## Finding an IDOR

The example is a small lab API with an invoice endpoint that checks you're **logged in** but not that the invoice is **yours**, the classic mistake. The test logs in as Ana and requests invoice numbers around her own:

```python
INVOICES = {101: ("ana", 120.00), 102: ("ben", 89.50), 103: ("ana", 42.10), 104: ("chen", 610.00)}
SESSIONS = {"tok-ana-7f3": "ana", "tok-ben-91c": "ben"}
def get_invoice_vulnerable(token, invoice_id):
    user = SESSIONS.get(token)
    if not user: return 401, "login required"
    if invoice_id not in INVOICES: return 404, "not found"
    owner, total = INVOICES[invoice_id]
    return 200, {"id": invoice_id, "owner": owner, "total": total}            # no ownership check
def get_invoice_fixed(token, invoice_id):
    user = SESSIONS.get(token)
    if not user: return 401, "login required"
    owner_total = INVOICES.get(invoice_id)
    if not owner_total or owner_total[0] != user: return 404, "not found"     # same answer for "not yours" and "missing"
    return 200, {"id": invoice_id, "owner": owner_total[0], "total": owner_total[1]}

print("no session:", get_invoice_vulnerable(None, 101))
for label, fn in [("vulnerable", get_invoice_vulnerable), ("fixed", get_invoice_fixed)]:
    leaked = [inv for inv in range(100, 106) if (r := fn("tok-ana-7f3", inv))[0] == 200 and r[1]["owner"] != "ana"]
    print(f"{label:10} as ana: other users' invoices readable -> {leaked}")
```

```text
no session: (401, 'login required')
vulnerable as ana: other users' invoices readable -> [102, 104]
fixed      as ana: other users' invoices readable -> []
```

Logged in as Ana, the vulnerable endpoint returns Ben's and Chen's invoices simply by changing the ID; the fixed version returns "not found" for anything that isn't hers (using the same response for missing and forbidden avoids revealing which IDs exist). Random IDs (UUIDs) make guessing harder but are **not** a fix: IDs leak through URLs, emails and logs. The fix is an **authorisation check on every request**, ideally centralised (policy middleware, ownership filters in queries such as `WHERE id = ? AND owner_id = ?`), with deny by default.

## Explaining fixes to developers

- Show the exact request and response, and the one-line change in the request that leads to unauthorised data.
- Explain the root cause ("authorisation is checked in the UI but not the API").
- Recommend the pattern, not just the patch: central authorisation, tests that call each endpoint as each role, and logging of denied access.

## Common mistakes

- **Testing with one account only**, missing horizontal flaws.
- **Trusting hidden UI elements** as security.
- **Recommending obscure IDs** instead of authorisation checks.
- **Ignoring APIs used by mobile apps**, which often lack checks the web UI has.
- **Locking real users out** with aggressive password guessing.

## Try it

A mobile app calls `PATCH /api/users/5521` with `{"email": "..."}` to update your profile. Design three access control tests.

Possible answer: (1) change 5521 to another user's ID (horizontal: can you change someone else's email, enabling account takeover through password reset?); (2) add fields like `"role": "admin"` or `"isVerified": true` to the body (mass assignment / vertical escalation); (3) send the request without a token or with an expired token, and as a lower-privileged role, checking for 401/403. Also try other methods (`DELETE /api/users/5521`).

## Summary

- Test authentication (passwords, lockout, MFA, reset), sessions (flags, rotation, invalidation, JWTs) and access control for every role.
- IDOR and missing function-level checks are the commonest serious findings; test horizontally and vertically with two accounts per role.
- Recommend server-side, centralised, deny-by-default authorisation checks on every request, not obscurity.

## Key terms

- **Broken access control:** Users acting outside their intended permissions.
- **IDOR:** Insecure direct object reference, accessing objects by changing identifiers.
- **Horizontal / vertical escalation:** Accessing peers' data / higher privileges.
- **Session fixation:** Forcing a known session ID on a victim.
- **Mass assignment:** Setting fields the user shouldn't control through extra request data.
