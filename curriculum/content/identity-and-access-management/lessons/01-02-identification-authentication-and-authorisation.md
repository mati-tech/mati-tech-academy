---
title: Identification, authentication and authorisation
module: 1
position: 2
minutes: 30
objectives:
  - Distinguish identification, authentication, authorisation and accounting
  - Describe authentication factors and assurance levels
  - Explain sessions and tokens
skills: [identity-authentication]
sources:
  - title: "NIST SP 800-63-4: Digital Identity Guidelines"
    url: https://pages.nist.gov/800-63-4/
  - title: "OWASP Session Management Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html
---

## Why this matters

"Login" hides four separate steps. Mixing them up causes real bugs: an API that checks a user is logged in but not whether they own the record they're reading, or logs that can't show who did what. Clear terms make designs and incident reports precise.

## The four As (IAAA)

| Step | Question | Example |
|---|---|---|
| **Identification** | Who do you claim to be? | Typing `anna@shop.ru` |
| **Authentication** | Prove it | Password plus a code from an app |
| **Authorisation** | What may you do? | Anna may view orders but not refunds |
| **Accounting (auditing)** | What did you do? | Log: anna refunded order 1042 at 14:03 |

Authentication happens once per session; authorisation happens on **every** request. The most common web vulnerability class in the OWASP Top 10, **broken access control**, is an authorisation failure: the user is genuinely logged in but reaches data they shouldn't.

## Authentication factors

- **Something you know**: password, PIN.
- **Something you have**: phone app, hardware security key, smart card.
- **Something you are**: fingerprint, face (usually unlocks a "have" factor locally).

**Multi-factor authentication** combines different categories. Two passwords are still one factor.

## Assurance levels

NIST SP 800-63 defines **authenticator assurance levels**:

- **AAL1**: single factor, such as a password.
- **AAL2**: two factors, such as a password plus an authenticator app.
- **AAL3**: hardware-based, phishing-resistant authentication, such as a FIDO2 security key.

Higher-risk actions (changing payout details, admin consoles) should require higher assurance, sometimes with **step-up authentication**: asking again for a stronger factor at that moment.

## Sessions and tokens

After authentication, the system issues something the client presents on later requests:

- **Session cookie**: a random session ID; the server stores session data. Easy to revoke.
- **Token** (often a JWT): signed data carrying the user's identity and claims. Servers verify it without a lookup, but revoking it before expiry is harder.

Protect them like passwords: `Secure`, `HttpOnly` and `SameSite` cookie flags, short lifetimes, rotation after login (to prevent **session fixation**), and invalidation on logout and password change.

```python
import secrets, time

SESSIONS = {}
def login(user, ttl=900):
    sid = secrets.token_urlsafe(32)              # unpredictable, about 256 bits of randomness
    SESSIONS[sid] = {"user": user, "expires": time.time() + ttl}
    return sid

def current_user(sid):
    s = SESSIONS.get(sid)
    if not s or s["expires"] < time.time():
        SESSIONS.pop(sid, None)
        return None
    return s["user"]

def can_view_order(user, order):                  # authorisation: checked on every request
    return order["owner"] == user or user == "support-lead"

sid = login("anna")
orders = {1042: {"owner": "anna"}, 1043: {"owner": "oleg"}}
user = current_user(sid)
for oid, order in orders.items():
    print(oid, "allowed" if can_view_order(user, order) else "denied (authenticated, not authorised)")
print("forged session:", current_user("guess123"))
print("session id length:", len(sid))
```

```text
1042 allowed
1043 denied (authenticated, not authorised)
forged session: None
session id length: 43
```

## Common mistakes

- **Checking authentication but not authorisation** on each object (insecure direct object references).
- **Predictable session IDs** or IDs in URLs.
- **Long-lived sessions and tokens** that are never revoked.
- **Logging passwords or tokens** while trying to improve accounting.
- **Calling two knowledge factors "MFA".**

## Try it

For a banking app, classify these: entering a phone number, an SMS code, viewing only your own accounts, and a log entry "transfer by user 77 at 09:12". Which assurance level should a new payee require?

Possible answer: identification, authentication (a weak "have" factor), authorisation, accounting. Adding a payee is high risk, so require step-up to at least AAL2 with a phishing-resistant factor if possible.

## Summary

- Identification claims, authentication proves, authorisation decides on every request, accounting records.
- Factors are know, have and are; MFA combines categories; assurance levels match strength to risk.
- Sessions and tokens carry the result of authentication and must be protected, short-lived and revocable.

## Key terms

- **Authentication:** Verifying a claimed identity.
- **Authorisation:** Deciding what an authenticated identity may do.
- **Accounting:** Recording actions for audit.
- **Authenticator assurance level (AAL):** NIST's measure of authentication strength.
- **Step-up authentication:** Requiring a stronger factor for a sensitive action.
- **Session fixation:** An attack reusing a session ID set before login.
