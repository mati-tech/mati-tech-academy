---
title: Sessions, tokens and CSRF
module: 3
position: 2
minutes: 35
objectives:
  - Manage sessions and cookies securely
  - Validate JWTs correctly
  - Prevent cross-site request forgery
skills: [secure-coding-practices]
sources:
  - title: "OWASP Session Management Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html
  - title: "OWASP Cross-Site Request Forgery Prevention Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html
  - title: "RFC 8725: JSON Web Token Best Current Practices"
    url: https://www.rfc-editor.org/rfc/rfc8725
---

## Why this matters

After login, the **session** is the user's identity: whoever holds the session cookie or token *is* the user. Weak session handling lets attackers hijack accounts without ever knowing a password, and browsers' automatic sending of cookies enables **cross-site request forgery**, where another site makes a user's browser act on yours.

## Server-side sessions

The classic approach: the server stores session data and gives the browser a random **session ID** in a cookie.

- IDs must be long and random (128 bits or more from a cryptographic generator, such as `secrets.token_urlsafe(32)`).
- **Regenerate the ID at login** and at privilege changes (prevents session fixation).
- **Expire** sessions: idle timeout (for example 15–30 minutes for sensitive apps) and absolute timeout; invalidate on logout on the server.
- Cookie attributes:

```text
Set-Cookie: session=2f8Qk...; Path=/; Secure; HttpOnly; SameSite=Lax; Max-Age=1800
```

| Attribute | Purpose |
|---|---|
| `Secure` | Sent only over HTTPS |
| `HttpOnly` | Not readable by JavaScript (limits XSS theft) |
| `SameSite=Lax` or `Strict` | Not sent on most cross-site requests (CSRF protection) |
| `__Host-` name prefix | Forces Secure, Path=/ and no Domain: can't be set by subdomains |

## Tokens and JWTs

APIs often use **bearer tokens**, frequently **JSON Web Tokens** (JWT): a base64url header and payload with a signature. Anyone can read the payload (it's not encrypted); the signature proves it wasn't changed. Validation must check **everything**:

```python
import base64, hashlib, hmac, json, time

def b64u(data: bytes) -> str: return base64.urlsafe_b64encode(data).rstrip(b"=").decode()
def unb64u(s: str) -> bytes: return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))

KEY = b"demo-key-from-a-secret-store-not-from-code"

def sign(payload: dict) -> str:
    h, p = b64u(json.dumps({"alg": "HS256", "typ": "JWT"}).encode()), b64u(json.dumps(payload).encode())
    sig = hmac.new(KEY, f"{h}.{p}".encode(), hashlib.sha256).digest()
    return f"{h}.{p}.{b64u(sig)}"

def verify(token: str, *, audience: str, now: float) -> dict:
    h, p, s = token.split(".")
    header = json.loads(unb64u(h))
    if header.get("alg") != "HS256":                       # never let the token choose the algorithm
        raise ValueError(f"unexpected alg {header.get('alg')!r}")
    expected = hmac.new(KEY, f"{h}.{p}".encode(), hashlib.sha256).digest()
    if not hmac.compare_digest(expected, unb64u(s)):
        raise ValueError("bad signature")
    claims = json.loads(unb64u(p))
    if claims.get("aud") != audience: raise ValueError("wrong audience")
    if now >= claims["exp"]: raise ValueError("expired")
    return claims

now = 1_800_000_000
good = sign({"sub": "user:42", "role": "student", "aud": "academy-api", "exp": now + 900})
forged_payload = b64u(json.dumps({"sub": "user:42", "role": "admin", "aud": "academy-api", "exp": now + 900}).encode())
tampered = ".".join([good.split(".")[0], forged_payload, good.split(".")[2]])
none_alg = b64u(b'{"alg":"none","typ":"JWT"}') + "." + forged_payload + "."

for name, tok, t, aud in [("valid", good, now, "academy-api"), ("tampered role", tampered, now, "academy-api"),
                          ("alg=none", none_alg, now, "academy-api"), ("other audience", good, now, "billing-api"),
                          ("expired", good, now + 3600, "academy-api")]:
    try: print(f"{name:15} -> accepted {verify(tok, audience=aud, now=t)}")
    except ValueError as e: print(f"{name:15} -> rejected: {e}")
```

```text
valid           -> accepted {'sub': 'user:42', 'role': 'student', 'aud': 'academy-api', 'exp': 1800000900}
tampered role   -> rejected: bad signature
alg=none        -> rejected: unexpected alg 'none'
other audience  -> rejected: wrong audience
expired         -> rejected: expired
```

JWT rules (RFC 8725): fix the allowed algorithm(s) on the server and reject `none`; verify the signature, `exp`, `nbf`, `iss` and `aud`; keep lifetimes short and use refresh tokens with rotation; don't put secrets or personal data in the payload; use a maintained library (PyJWT, jose4j, `jsonwebtoken`) with explicit algorithms. Revoking JWTs before expiry needs extra machinery (deny lists or short lifetimes), which is one reason server-side sessions remain a good default for browser apps.

**Where to keep tokens in browsers**: `localStorage` is readable by any script (XSS steals it); `HttpOnly` cookies aren't, but then CSRF protection is needed. Many teams use a backend-for-frontend (BFF) that keeps tokens server-side and gives the browser a session cookie.

## Cross-site request forgery

If `bank.example` accepts `POST /transfer` with only the session cookie as authentication, a page on `evil.example` can submit a hidden form to it, and the browser attaches the victim's cookie. Defences:

1. **SameSite cookies** (`Lax` default in modern browsers blocks cross-site POSTs; `Strict` is stronger).
2. **Anti-CSRF tokens**: a random per-session (or per-request) token in forms or headers, checked on the server for every state-changing request (frameworks: Django's CSRF middleware, Spring Security, ASP.NET antiforgery).
3. **Check `Origin`/`Sec-Fetch-Site` headers** for state-changing requests.
4. Never change state with `GET`.

APIs authenticated only with `Authorization: Bearer` headers (not cookies) aren't vulnerable to classic CSRF, because browsers don't attach those automatically.

## Common mistakes

- **Predictable session IDs** or no regeneration at login.
- **Sessions that never expire** or survive logout.
- **JWTs validated without checking `alg`, `aud` or `exp`**, or "verified" by decoding only.
- **Tokens in `localStorage`** in apps vulnerable to XSS.
- **State-changing GET requests** and missing CSRF tokens on cookie-authenticated forms.

## Try it

A mobile app and a web app share an API. The web app uses a cookie session; the mobile app uses bearer tokens. Which CSRF protections are needed where?

Possible answer: the cookie-authenticated web endpoints need CSRF protection: `SameSite=Lax` or `Strict` cookies plus anti-CSRF tokens (or verified `Origin` headers) on all state-changing requests, and no state changes via GET. Requests authenticated with bearer tokens in the `Authorization` header aren't exposed to classic CSRF, but the API must not also accept the session cookie on those endpoints, or the protection is bypassed; and the tokens themselves need short lifetimes, rotation and secure storage on the device (Keychain/Keystore).

## Summary

- Sessions need long random IDs, regeneration at login, timeouts, server-side logout and Secure, HttpOnly, SameSite cookies.
- Validate JWTs completely: fixed algorithm, signature, expiry, issuer and audience; keep them short-lived and free of secrets.
- Prevent CSRF with SameSite cookies, anti-CSRF tokens, origin checks and no state-changing GETs.

## Key terms

- **Session ID:** A random identifier linking requests to a server-side session.
- **Session fixation:** Forcing a known session ID on a victim before login.
- **JWT:** JSON Web Token, a signed set of claims.
- **Bearer token:** A token that grants access to whoever presents it.
- **CSRF:** Cross-site request forgery, making a browser send unwanted authenticated requests.
- **SameSite:** A cookie attribute controlling cross-site sending.
