---
title: Password attacks and credential hygiene
module: 4
position: 1
minutes: 40
objectives:
  - Explain how password hashes are attacked
  - Compare hash algorithms
  - Recommend credential controls
skills: [pentest-discovery-exploitation, pentest-reporting]
sources:
  - title: "NIST SP 800-63B: Digital identity guidelines, authentication"
    url: https://pages.nist.gov/800-63-4/sp800-63b.html
  - title: "OWASP: Password storage cheat sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html
  - title: "Verizon Data Breach Investigations Report"
    url: https://www.verizon.com/business/resources/reports/dbir/
---

## Why this matters

Stolen and weak credentials are behind a large share of breaches year after year (the Verizon DBIR consistently lists them as a leading initial access method). In tests, credentials are often the shortest path: a password sprayed against a VPN, a hash recovered from a compromised server and cracked offline, a password reused across systems. Understanding how attacks on passwords work lets you demonstrate the risk convincingly and recommend controls that actually help.

## Online and offline attacks

| Attack | How | Defence |
|---|---|---|
| **Brute force / guessing** online | Try many passwords against one account | Rate limiting, lockout, MFA |
| **Password spraying** | Try one common password (Winter2026!) against many accounts | Breached/common password blocking, MFA, detection |
| **Credential stuffing** | Reuse username/password pairs from other breaches | MFA, breached password checks, unique passwords |
| **Offline cracking** | Recover hashes, then guess at billions per second with GPUs (hashcat, John the Ripper) | Slow, salted hashes (Argon2id, scrypt, bcrypt), long passwords |
| **Pass-the-hash / relaying** (Windows) | Use NTLM hashes directly without cracking | Disable NTLM where possible, SMB signing, tiering |

In tests, online guessing must respect the rules of engagement (lockout thresholds!), and cracking happens offline on hashes collected during the test, on the tester's own hardware, with results protected like any client data.

## Why the hash algorithm matters

The example measures how many guesses per second this machine can make against different password storage schemes, then cracks a set of **lab** hashes with a small wordlist to show why fast hashes fail:

```python
import hashlib, time, os
def rate(fn, n):
    t = time.perf_counter()
    for i in range(n): fn(f"guess{i}".encode())
    return n / (time.perf_counter() - t)
salt = os.urandom(16)
schemes = {
    "MD5 (unsalted)": (lambda p: hashlib.md5(p).digest(), 200_000),
    "SHA-256 (salted)": (lambda p: hashlib.sha256(salt + p).digest(), 200_000),
    "PBKDF2-SHA256, 600k iter.": (lambda p: hashlib.pbkdf2_hmac("sha256", p, salt, 600_000), 3),
    "scrypt n=2^15, r=8": (lambda p: hashlib.scrypt(p, salt=salt, n=2**15, r=8, p=1, maxmem=64 * 2**20), 6),
}
for name, (fn, n) in schemes.items():
    print(f"{name:28} {rate(fn, n):>12,.0f} guesses/second on one CPU core")

lab_hashes = {u: hashlib.md5(p.encode()).hexdigest() for u, p in
              {"anna": "Winter2026!", "boris": "password1", "chen": "qwerty123", "dina": "c7#Lp!w9Zr-tq4"}.items()}
wordlist = ["123456", "password", "password1", "qwerty123", "Summer2026!", "Winter2026!", "letmein"]
lookup = {hashlib.md5(w.encode()).hexdigest(): w for w in wordlist}
cracked = {u: lookup[h] for u, h in lab_hashes.items() if h in lookup}
print(f"\ncracked {len(cracked)} of {len(lab_hashes)} lab MD5 hashes with a {len(wordlist)}-word list: {cracked}")
```

```text
MD5 (unsalted)                  1,772,976 guesses/second on one CPU core
SHA-256 (salted)                2,553,044 guesses/second on one CPU core
PBKDF2-SHA256, 600k iter.              12 guesses/second on one CPU core
scrypt n=2^15, r=8                     14 guesses/second on one CPU core

cracked 3 of 4 lab MD5 hashes with a 7-word list: {'anna': 'Winter2026!', 'boris': 'password1', 'chen': 'qwerty123'}
```

A single CPU core tries around two million MD5 or SHA-256 guesses per second, even in Python, (a GPU does billions), but only about a dozen PBKDF2 or scrypt guesses, so slow, salted hashes make offline cracking vastly more expensive. Still, three of four lab passwords fell to a seven-word list: they're common or follow patterns (Season+Year+!). Only the long random password survived. Real wordlists hold billions of leaked passwords plus mutation rules.

## Recommending controls

- **MFA**, ideally phishing-resistant (FIDO2/passkeys), on all remote access and admin accounts.
- Block common and breached passwords (NIST SP 800-63B); prefer length over complexity rules; no forced periodic changes without cause.
- Store passwords with **Argon2id, scrypt or bcrypt** (or PBKDF2 with high iteration counts where required), with unique salts.
- Rate limiting and lockout with care (lockout can be abused for denial of service); monitor for spraying.
- Password managers for staff; unique local admin passwords (Windows LAPS); remove credentials from scripts and shares.

## Common mistakes

- **Locking out real users** with careless guessing.
- **Storing cracked passwords** insecurely in notes.
- **Recommending complexity rules** instead of length, blocking and MFA.
- **Ignoring service accounts** with old, never-changed passwords.
- **Reporting "weak passwords"** without showing the business impact (what the account could reach).

## Try it

You recovered 2,000 NTLM hashes from a domain controller backup during an authorised test and cracked 41% in a day. How do you report this responsibly?

Possible answer: report aggregate statistics (percentage cracked, common patterns like Season+Year, number of privileged accounts cracked, password reuse between admin and normal accounts), not the passwords themselves; give privileged account names only to the client's security lead through a secure channel so they can be reset; securely delete the hashes and results after the agreed retention; recommend breached-password blocking, longer minimum length, MFA, LAPS, and protecting backups that contain the AD database.

## Summary

- Attackers guess online (brute force, spraying, stuffing) or crack hashes offline at enormous speed.
- Slow, salted hashing (Argon2id, scrypt, bcrypt) drastically reduces cracking rates, but weak and common passwords still fall.
- Recommend MFA, breached-password blocking, length, proper hashing, careful lockout and unique admin passwords, and report results responsibly.

## Key terms

- **Password spraying:** Trying a few common passwords across many accounts.
- **Credential stuffing:** Reusing leaked username/password pairs.
- **Offline cracking:** Guessing passwords against stolen hashes.
- **Salt:** Random data added to a password before hashing.
- **Key derivation function:** A deliberately slow hash for passwords (Argon2, scrypt, bcrypt, PBKDF2).
