---
title: Passwords and password storage
module: 2
position: 1
minutes: 30
objectives:
  - Apply modern password policy guidance
  - Store passwords with salted, slow hashes
  - Defend against brute force and credential stuffing
skills: [identity-authentication]
sources:
  - title: "NIST SP 800-63B-4: Passwords"
    url: https://pages.nist.gov/800-63-4/sp800-63b.html
  - title: "OWASP Password Storage Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html
  - title: "Have I Been Pwned: Pwned Passwords"
    url: https://haveibeenpwned.com/Passwords
---

## Why this matters

Passwords will be around for years, and databases of them get stolen. Whether a breach exposes millions of usable passwords or a pile of expensive-to-crack hashes depends entirely on how they were stored. Old password rules (complexity, monthly changes) also made security worse; current guidance is different.

## Modern password policy

NIST SP 800-63B-4 (2025) says verifiers should:

- Require at least **15 characters** when a password is the only factor, and at least **8** when it's part of MFA.
- Allow at least **64 characters**, spaces and Unicode, so people can use passphrases.
- **Not** impose composition rules (one uppercase, one symbol…).
- **Not** force periodic changes; require a change only on evidence of compromise.
- **Check new passwords against a blocklist** of common, breached and context-specific passwords (the company name, "Password2026").
- Allow paste so password managers work, and don't use password hints or security questions.

## Storing passwords

Never store passwords in plain text or with reversible encryption. Store a **hash** made by a **slow, salted password hashing function**:

- **Salt**: a random value per user, stored next to the hash, so identical passwords give different hashes and precomputed tables (rainbow tables) are useless.
- **Slow**: deliberately expensive (many iterations or lots of memory), so an attacker who steals the database can test far fewer guesses per second.
- **Algorithms** (OWASP order): **Argon2id**, then **scrypt**, **bcrypt**, or **PBKDF2** (required in some FIPS environments). Fast hashes such as MD5, SHA-1 or a single SHA-256 are wrong for passwords.

```python
import hashlib, hmac, os, time

def hash_password(password, salt=None, n=2**14, r=8, p=1):
    salt = salt or os.urandom(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=n, r=r, p=p, dklen=32)
    return f"scrypt${n}${r}${p}${salt.hex()}${digest.hex()}"

def verify_password(password, stored):
    _, n, r, p, salt, digest = stored.split("$")
    candidate = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=int(n), r=int(r), p=int(p), dklen=32)
    return hmac.compare_digest(candidate.hex(), digest)        # constant-time comparison

a = hash_password("correct horse battery staple")
b = hash_password("correct horse battery staple")
print("same password, different hashes:", a.split("$")[-1][:16], b.split("$")[-1][:16])
print("verify right:", verify_password("correct horse battery staple", a))
print("verify wrong:", verify_password("Correct horse battery staple", a))

guesses = 2000
t = time.perf_counter()
for _ in range(guesses): hashlib.sha256(b"guess").digest()
fast = guesses / (time.perf_counter() - t)
t = time.perf_counter()
for _ in range(20): hashlib.scrypt(b"guess", salt=b"x" * 16, n=2**14, r=8, p=1)
slow = 20 / (time.perf_counter() - t)
print(f"scrypt is roughly {fast / slow:,.0f} times slower per guess than SHA-256 on this machine")
```

```text
same password, different hashes: e6407fa8c616d8a0 a5611989678ef827
verify right: True
verify wrong: False
scrypt is roughly 118,440 times slower per guess than SHA-256 on this machine
```

The exact ratio depends on the machine and the parameters, but it's many thousands: an attack that would take a day against SHA-256 takes years against a well-tuned slow hash. Store the algorithm and parameters with each hash, as above, so you can raise the cost later and **rehash on next login**.

## Online attacks

- **Brute force** against one account: rate-limit and add increasing delays; avoid permanent lockouts, which let attackers lock out users on purpose.
- **Password spraying**: one common password tried against many accounts. Detect many accounts failing from one source.
- **Credential stuffing**: username–password pairs from other sites' breaches. Defend with breached-password checks, MFA, bot detection and alerts on unusual login sources.

## Common mistakes

- **Fast hashes or no salt.**
- **Comparing hashes with `==`**, which can leak timing; use a constant-time compare.
- **Complexity rules and forced rotation**, which push people to predictable patterns.
- **Error messages that reveal whether a username exists.**
- **Blocking password managers** by disabling paste.

## Try it

A site stores unsalted SHA-1 hashes and requires an uppercase letter, a digit and a change every 60 days. List three changes to make it match current guidance.

Possible answer: migrate to Argon2id (or scrypt/bcrypt) with per-user salts, rehashing each password at its next login (or wrapping the old hash in the new function now); drop composition rules and forced rotation in favour of a length minimum and a breached-password blocklist; add rate limiting and MFA.

## Summary

- Current guidance favours long passphrases, blocklists and no forced rotation or composition rules.
- Store passwords with a salted, slow hash such as Argon2id, scrypt, bcrypt or PBKDF2, with parameters stored alongside.
- Defend online attacks with rate limiting, breached-password checks, MFA and monitoring.

## Key terms

- **Salt:** A random per-user value mixed into a password hash.
- **Password hashing function:** A deliberately slow hash designed for passwords.
- **Rainbow table:** Precomputed hashes for cracking unsalted passwords.
- **Credential stuffing:** Trying breached username–password pairs on other sites.
- **Password spraying:** Trying a few common passwords against many accounts.
