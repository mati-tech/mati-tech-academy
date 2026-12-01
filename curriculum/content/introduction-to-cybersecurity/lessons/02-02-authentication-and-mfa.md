---
title: Authentication and MFA
module: 2
position: 2
minutes: 30
objectives:
  - Name the three kinds of authentication factor and why combining them helps
  - Explain how one-time codes work and compare SMS, app codes, push and passkeys
  - Describe current password rules from NIST SP 800-63B-4
  - Recognise attacks on authentication such as credential stuffing and MFA fatigue
skills: [identity-authentication]
sources:
  - title: "NIST SP 800-63B-4: Authentication and Authenticator Management"
    url: https://pages.nist.gov/800-63-4/sp800-63b.html
  - title: "RFC 6238: TOTP, Time-Based One-Time Password Algorithm"
    url: https://www.rfc-editor.org/rfc/rfc6238
  - title: "OWASP Multifactor Authentication Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Multifactor_Authentication_Cheat_Sheet.html
  - title: "FIDO Alliance: Passkeys"
    url: https://fidoalliance.org/passkeys/
---

## Why this matters

A password alone is a weak lock: people reuse them, phishing steals them, and leaked password lists are traded in bulk. **Multi-factor authentication (MFA)** adds a second, different kind of proof, so a stolen password isn't enough. Turning on MFA is one of the most effective single steps against account takeover, for you and for every system you build.

## Three kinds of factor

| Factor | Something you… | Examples |
| --- | --- | --- |
| Knowledge | **know** | Password, PIN |
| Possession | **have** | Phone with an authenticator app, a hardware security key, a bank card |
| Inherence | **are** | Fingerprint, face |

**MFA** means factors of **different kinds**. A password plus a security question is not MFA: both are things you know, and both can be phished or guessed. A password plus a code from your phone is: an attacker would need your password **and** your phone.

## How one-time codes work

Authenticator apps (such as Google Authenticator, Microsoft Authenticator or open-source apps) generate **time-based one-time passwords (TOTP)**, standardised in RFC 6238:

1. When you set up MFA, the site and your app share a **secret key** (that's what the QR code contains).
2. Every 30 seconds, both sides compute a code from the secret and the current time.
3. You type the app's code; the site checks it against its own calculation.

The code changes constantly and the secret never travels again. Here's the whole algorithm in Python, checked against the official test values from the RFC:

```python
import hashlib
import hmac
import struct
import time

def totp(secret: bytes, at: float, digits: int = 6, step: int = 30) -> str:
    counter = int(at // step)                       # which 30-second window we're in
    mac = hmac.new(secret, struct.pack(">Q", counter), hashlib.sha1).digest()
    offset = mac[-1] & 0x0F                         # "dynamic truncation" from RFC 4226
    code = int.from_bytes(mac[offset:offset + 4], "big") & 0x7FFFFFFF
    return str(code % 10 ** digits).zfill(digits)

secret = b"12345678901234567890"                    # the test secret from RFC 6238
print(totp(secret, 59, digits=8))                   # RFC 6238 expects 94287082
print(totp(secret, 1111111109, digits=8))           # RFC 6238 expects 07081804
print("Now:", totp(secret, time.time()))
```

```text
94287082
07081804
Now: 143808
```

(The last line changes every 30 seconds.) Notice what this means for security: anyone who has the secret can generate valid codes, so it must be protected like a password, on the server and in backups.

## Comparing second factors

| Method | Strengths | Weaknesses |
| --- | --- | --- |
| SMS code | Easy; works on any phone | SIM-swap fraud can redirect your number; codes can be phished |
| Authenticator app (TOTP) | Works offline; not tied to the phone number | Codes can still be typed into a fake site by a tricked user |
| Push notification ("Approve?") | Very easy | **MFA fatigue**: attackers trigger endless prompts until someone taps Approve. Number matching (type the number shown on screen) reduces this |
| **Passkeys and security keys** (FIDO2/WebAuthn) | **Phishing-resistant**: the key is bound to the real site's domain and simply won't work on a fake one; nothing to type | Need a supporting device or key; account recovery needs planning |

Any MFA is far better than none. Where possible, prefer **passkeys** or security keys, especially for administrators and email accounts (which can reset everything else). And keep the **recovery codes** a site gives you somewhere safe, such as your password manager or on paper.

## Passwords, the modern rules

NIST SP 800-63B-4 (2025), the US government's digital identity guideline used widely around the world, sets rules for services that check passwords. Some may surprise you:

| Rule | NIST says |
| --- | --- |
| Minimum length | At least **15** characters when the password is the only factor; at least **8** when it's used with MFA |
| Maximum length | Allow at least **64** characters |
| Composition rules | **Don't** require mixtures like "one capital, one digit, one symbol" |
| Regular changes | **Don't** force periodic changes; **do** force a change when there's evidence of compromise |
| Blocklist | **Do** reject passwords that are common, expected or known to be leaked |
| Password managers | **Do** allow password managers, autofill and pasting |
| Hints and security questions | **Don't** use hints or security questions |

Why? Rules like "capital + digit + symbol" and "change every 90 days" push people to `Password1!` then `Password2!`: predictable and easy to crack. **Length** and **not being on a leaked list** matter far more. A passphrase of several random words is long, strong and memorable.

For yourself: use a **password manager** to generate a unique random password for every site, protect the manager with one long passphrase and MFA, and turn on MFA everywhere it matters.

## Attacks on authentication

| Attack | How it works | Defence |
| --- | --- | --- |
| **Credential stuffing** | Trying username/password pairs leaked from one site on many others | Unique passwords; MFA; checking new passwords against leaked lists |
| **Password spraying** | Trying a few common passwords against many accounts, slowly | Blocklists of common passwords; MFA; monitoring failed logins |
| **Brute force** | Trying many passwords against one account | Rate limiting, delays after failures, long passwords |
| **Phishing** | Tricking users into typing credentials into a fake site | Passkeys; training; password managers |
| **MFA fatigue** | Flooding a user with push prompts | Number matching; reporting unexpected prompts |

> [!WARNING]
> If you ever get an MFA prompt or code you didn't request, someone has your password. Deny it, change the password, and report it.

## Try it

1. Turn on MFA for your most important account (usually email) with an authenticator app or a passkey. Save the recovery codes safely.
2. Run the TOTP program. In the first `print`, change `digits=8` to `digits=6`. How does the 6-digit code relate to the 8-digit one, and why? (Look at the `%` in the function.)
3. Explain why "password + security question" is not MFA.
4. A website requires passwords of 8–12 characters with a symbol, and a change every 60 days. List what NIST would change.
5. If your password manager doesn't fill in your password on a login page, what might that tell you?

## Summary

- Factors: something you know, have or are; MFA combines different kinds.
- TOTP apps compute a new code every 30 seconds from a shared secret and the time.
- SMS is the weakest MFA; passkeys and security keys resist phishing.
- NIST: long passwords (15+ alone, 8+ with MFA), no composition rules, no forced periodic changes, block leaked passwords, allow password managers.
- Credential stuffing, spraying, brute force and MFA fatigue are defeated by unique passwords, MFA and rate limiting.

## Key terms

- **Authentication factor:** A category of proof: knowledge, possession or inherence.
- **MFA:** Multi-factor authentication, combining factors of different kinds.
- **TOTP:** A time-based one-time password computed from a shared secret and the current time.
- **Passkey:** A phishing-resistant credential (FIDO2/WebAuthn) bound to a site's domain.
- **Credential stuffing:** Using credentials leaked from one service to log in to others.
