---
title: Authentication and passwords
module: 3
position: 1
minutes: 35
objectives:
  - Store passwords with modern hashing
  - Defend against credential attacks
  - Add multi-factor authentication
skills: [secure-coding-practices]
sources:
  - title: "OWASP Password Storage Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html
  - title: "NIST SP 800-63B: Digital Identity Guidelines — Authentication"
    url: https://pages.nist.gov/800-63-4/sp800-63b.html
  - title: "Have I Been Pwned: Pwned Passwords API"
    url: https://haveibeenpwned.com/API/v3#PwnedPasswords
---

## Why this matters

Stolen or guessed credentials are one of the most common ways attackers get in. Attackers try leaked passwords from other sites (**credential stuffing**), common passwords across many accounts (**password spraying**), and, when they steal a database, crack the hashes offline. Good authentication makes each of these expensive.

## Storing passwords

Never store passwords in plain text, encrypted (keys leak), or with fast hashes (MD5, SHA-1, SHA-256 alone): GPUs compute billions of these per second. Use a **slow, salted password hashing function**: **Argon2id** (preferred), **scrypt**, **bcrypt**, or PBKDF2 with a high iteration count where compliance requires it.

```python
import hashlib, hmac, os, time

def hash_password(password: str, *, n=2**14, r=8, p=1) -> str:
    salt = os.urandom(16)                                  # unique per password
    dk = hashlib.scrypt(password.encode(), salt=salt, n=n, r=r, p=p, dklen=32)
    return f"scrypt${n}${r}${p}${salt.hex()}${dk.hex()}"   # parameters stored for future upgrades

def verify_password(password: str, stored: str) -> bool:
    _, n, r, p, salt, dk = stored.split("$")
    candidate = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=int(n), r=int(r), p=int(p), dklen=32)
    return hmac.compare_digest(candidate, bytes.fromhex(dk))   # constant-time comparison

h1, h2 = hash_password("correct horse battery staple"), hash_password("correct horse battery staple")
print("same password, different hashes:", h1[:40] != h2[:40])
print("verify right:", verify_password("correct horse battery staple", h1), "| verify wrong:", verify_password("Correct horse", h1))

t = time.perf_counter(); hash_password("x"); slow = time.perf_counter() - t
t = time.perf_counter()
for _ in range(10000): hashlib.sha256(b"x").digest()
fast = (time.perf_counter() - t) / 10000
print(f"one scrypt hash ≈ {slow * 1000:.0f} ms; one SHA-256 ≈ {fast * 1e6:.2f} µs  (≈{slow / fast:,.0f}× slower to guess)")
```

```text
same password, different hashes: True
verify right: True | verify wrong: False
one scrypt hash ≈ 25 ms; one SHA-256 ≈ 0.26 µs  (≈96,124× slower to guess)
```

The **salt** makes identical passwords hash differently and defeats precomputed tables; the **work factor** makes each guess expensive. Store the parameters so you can raise them later and rehash on next login. In production, prefer a maintained library (`argon2-cffi`, `passlib`/`pwdlib`, Spring Security, ASP.NET Identity) over hand-written code.

## Password policy (NIST SP 800-63B)

- Require at least 15 characters when the password is the only factor (at least 8 when it is used with MFA, per revision 4), allow at least 64, and allow spaces and all Unicode.
- **Check against breached and common password lists** (for example the Pwned Passwords k-anonymity API, which never sees the full password or hash).
- **Don't** require arbitrary composition rules (one uppercase, one symbol...) or periodic changes without reason; they lead to predictable passwords. Force a change when compromise is suspected.
- Allow paste and password managers.

## Defending the login

- **Rate limiting and throttling** per account and per IP, with increasing delays; lock-outs can be abused for denial of service, so prefer throttling plus CAPTCHA or risk-based checks.
- **Generic error messages** ("Invalid email or password") and identical timing for unknown users, to prevent account enumeration (also on registration and password reset).
- **Monitor** for credential stuffing: many accounts, few attempts each, from many IPs.
- **Secure password reset**: random single-use tokens with short expiry (lesson 1.2's STRIDE exercise), sent only to the registered channel.

## Multi-factor authentication

MFA combines something you know (password), have (phone, key) or are (biometrics). Strength varies:

| Method | Notes |
|---|---|
| **Passkeys / WebAuthn (FIDO2)** | Phishing-resistant: credentials are bound to the site's origin. Best option. |
| Hardware security keys | FIDO2/U2F keys; also phishing-resistant |
| TOTP apps | Codes from an authenticator app; can be phished in real time |
| Push notifications | Vulnerable to "MFA fatigue" spam; use number matching |
| SMS codes | Better than nothing; vulnerable to SIM swapping and interception |

Require MFA at least for administrators and sensitive actions, and offer passkeys to everyone. Prefer established identity providers (Keycloak, Auth0, Entra ID, Okta, or your framework's audited auth module) over building authentication yourself.

## Common mistakes

- **Fast or unsalted hashes**, or reversible encryption of passwords.
- **Comparing secrets with `==`**, leaking timing information (use constant-time comparison).
- **Account enumeration** through different messages or timing.
- **No rate limiting** on login, reset or MFA verification.
- **Custom-built authentication** when a proven provider would do.

## Try it

You inherit a database with 200,000 passwords hashed as unsalted MD5. How do you migrate without forcing everyone to reset immediately?

Possible answer: wrap the old hashes: compute `argon2id(md5_hash)` for every account now (so the MD5 values are no longer stored on their own), marking them as "legacy-wrapped"; at each successful login (verify by `argon2id(md5(password))`), rehash the real password directly with Argon2id and clear the flag. Meanwhile check passwords against breach lists at login, add MFA, and force resets for accounts that never log in within a set period. Treat the old MD5 database and backups as compromised-sensitive and delete them.

## Summary

- Store passwords with slow, salted functions (Argon2id, scrypt, bcrypt) and constant-time comparison; store parameters for upgrades.
- Follow NIST guidance: length over complexity, breached-password checks, no forced periodic changes.
- Rate-limit and monitor logins, avoid enumeration, and add MFA, ideally phishing-resistant passkeys.

## Key terms

- **Credential stuffing:** Trying leaked username–password pairs on other sites.
- **Password spraying:** Trying a few common passwords across many accounts.
- **Salt:** Random data added to each password before hashing.
- **Work factor:** Parameters making a hash deliberately slow.
- **Constant-time comparison:** Comparison whose duration doesn't depend on where values differ.
- **Passkey (WebAuthn):** A phishing-resistant public-key credential bound to a website.
