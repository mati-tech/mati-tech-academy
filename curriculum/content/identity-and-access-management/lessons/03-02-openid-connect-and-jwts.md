---
title: OpenID Connect and JWTs
module: 3
position: 2
minutes: 30
objectives:
  - Explain how OpenID Connect adds identity to OAuth
  - Read and validate a JWT
  - Avoid common token mistakes
skills: [identity-authentication]
sources:
  - title: "OpenID Connect Core 1.0"
    url: https://openid.net/specs/openid-connect-core-1_0.html
  - title: "RFC 7519: JSON Web Token"
    url: https://datatracker.ietf.org/doc/html/rfc7519
  - title: "RFC 8725: JWT Best Current Practices"
    url: https://datatracker.ietf.org/doc/html/rfc8725
---

## Why this matters

**OpenID Connect (OIDC)** is how modern apps do login: "Sign in with Google/Microsoft/Apple", Keycloak and most SaaS SSO. It's built on OAuth 2.0 and uses **JSON Web Tokens (JWTs)**. Validating tokens correctly is the developer's job, and skipping a check is a direct route to account takeover.

## What OIDC adds

- The `openid` scope in an OAuth request turns it into an OIDC login.
- The token response includes an **ID token**: a signed JWT saying **who** the user is, **who issued** it and **which app** it's for.
- A **UserInfo** endpoint returns profile claims.
- **Discovery** (`/.well-known/openid-configuration`) publishes the issuer's endpoints and the **JWKS** URL with its public signing keys.

The **ID token** is for the client app (proof of login). The **access token** is for APIs. Don't swap them.

## Anatomy of a JWT

A JWT is three base64url parts joined by dots: `header.payload.signature`.

- **Header**: `{"alg": "RS256", "kid": "key-2026"}`.
- **Payload (claims)**: `iss` (issuer), `sub` (stable user ID), `aud` (audience: your client ID), `exp` (expiry), `iat` (issued at), `nonce`, plus `email`, `name` and so on.
- **Signature** over the first two parts.

The payload is **encoded, not encrypted**: anyone can read it. Never put secrets in it.

## Validating a token

```python
import base64, hashlib, hmac, json, time

def b64url(b): return base64.urlsafe_b64encode(b).rstrip(b"=").decode()
def unb64(s): return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))

KEY = b"demo-shared-secret-use-RS256-with-JWKS-in-real-OIDC"
def sign(claims, alg="HS256"):
    head = b64url(json.dumps({"alg": alg, "typ": "JWT"}).encode())
    body = b64url(json.dumps(claims).encode())
    sig = b64url(hmac.new(KEY, f"{head}.{body}".encode(), hashlib.sha256).digest()) if alg == "HS256" else ""
    return f"{head}.{body}.{sig}"

def validate(token, issuer, audience, now):
    head, body, sig = token.split(".")
    header = json.loads(unb64(head))
    if header.get("alg") != "HS256":                      # allow-list the algorithm; never trust the header's choice
        return "rejected: unexpected alg " + header.get("alg", "?")
    expected = b64url(hmac.new(KEY, f"{head}.{body}".encode(), hashlib.sha256).digest())
    if not hmac.compare_digest(sig, expected): return "rejected: bad signature"
    c = json.loads(unb64(body))
    if c["iss"] != issuer: return "rejected: wrong issuer"
    if c["aud"] != audience: return "rejected: wrong audience"
    if c["exp"] <= now: return "rejected: expired"
    return f"ok: sub={c['sub']} email={c['email']}"

now = 1_766_400_000
claims = {"iss": "https://id.example.com", "sub": "248289761001", "aud": "shop-web", "email": "anna@example.com",
          "iat": now, "exp": now + 300}
good = sign(claims)
print("payload anyone can read:", json.loads(unb64(good.split(".")[1]))["email"])
print(validate(good, "https://id.example.com", "shop-web", now))

head, body, sig = good.split(".")
tampered = json.loads(unb64(body)); tampered["sub"] = "1"                     # attacker edits the payload
print(validate(f"{head}.{b64url(json.dumps(tampered).encode())}.{sig}", "https://id.example.com", "shop-web", now))
print(validate(sign(claims, alg="none"), "https://id.example.com", "shop-web", now))          # the "alg: none" trick
print(validate(good, "https://id.example.com", "admin-portal", now))
print(validate(good, "https://id.example.com", "shop-web", now + 600))
```

```text
payload anyone can read: anna@example.com
ok: sub=248289761001 email=anna@example.com
rejected: bad signature
rejected: unexpected alg none
rejected: wrong audience
rejected: expired
```

Real OIDC providers sign with **RS256 or ES256** (asymmetric): your app fetches the public key matching the header's `kid` from the provider's JWKS URL and verifies with a library (`PyJWT`, `jose`, Spring Security, ASP.NET). The checks are the same: algorithm allow-list, signature, `iss`, `aud`, `exp` (with a little clock-skew leeway), and `nonce` for ID tokens.

## Token handling

- **Lifetimes**: access and ID tokens in minutes; use refresh tokens (rotated) for longer sessions.
- **Revocation**: JWTs are valid until they expire, so keep them short, or check a revocation list or use opaque tokens with **introspection** for high-risk APIs.
- **Storage in browsers**: prefer a **backend-for-frontend** that keeps tokens server-side and gives the browser an `HttpOnly` cookie; tokens in `localStorage` are exposed to any XSS.
- **Use `sub`** (with `iss`) as the user's stable key, not `email`, which can change or be reassigned.

## Common mistakes

- **Decoding without verifying** the signature.
- **Accepting `alg: none`** or letting the token pick the algorithm (including HS256/RS256 confusion).
- **Skipping the audience check**, so a token for another app works on yours.
- **Putting sensitive data in claims.**
- **Matching accounts by email** from unverified or untrusted issuers.

## Try it

A colleague says: "The JWT payload has `role: admin`, so the API can just read it." What must be true for that to be safe?

Possible answer: the API must verify the signature with the issuer's key (algorithm allow-listed), and check `iss`, `aud` and `exp`. The role must be set by a trusted issuer, not chosen by the user, and the token should be short-lived so a removed admin role stops working quickly.

## Summary

- OIDC adds an ID token, UserInfo and discovery to OAuth to provide login.
- JWTs are signed, readable claims; validate algorithm, signature, issuer, audience, expiry and nonce with a library.
- Keep tokens short-lived, store them safely and key users by `iss` + `sub`.

## Key terms

- **OpenID Connect (OIDC):** An identity layer on OAuth 2.0.
- **ID token:** A JWT proving a user's authentication to a client.
- **JWT:** A compact, signed token of JSON claims.
- **Claim:** A statement in a token, such as `sub` or `exp`.
- **JWKS:** A published set of public keys for verifying tokens.
- **Audience (aud):** The intended recipient of a token.
