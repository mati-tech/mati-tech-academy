---
title: Multi-factor authentication and passkeys
module: 2
position: 2
minutes: 30
objectives:
  - Compare MFA methods by strength
  - Explain how TOTP works
  - Explain phishing-resistant passkeys and FIDO2
skills: [identity-authentication]
sources:
  - title: "RFC 6238: TOTP"
    url: https://datatracker.ietf.org/doc/html/rfc6238
  - title: "FIDO Alliance: Passkeys"
    url: https://fidoalliance.org/passkeys/
  - title: "CISA: Multifactor authentication"
    url: https://www.cisa.gov/mfa
---

## Why this matters

MFA stops most automated attacks that rely on stolen passwords. But not all MFA is equal: attackers now routinely phish one-time codes in real time and spam push notifications until a tired user taps "Approve". Knowing which methods resist which attacks lets you choose well.

## MFA methods compared

| Method | How it works | Main weakness | Phishing-resistant? |
|---|---|---|---|
| SMS / voice code | Code sent to a phone number | SIM swap, interception, phishing | No |
| Email code or link | Code sent by email | Email compromise, phishing | No |
| TOTP app | Time-based code from a shared secret | Code can be phished in real time | No |
| Push approval | Tap "Approve" in an app | MFA fatigue (push bombing) | No, unless number matching and context are used |
| **FIDO2 / passkey** | Public-key signature bound to the website's origin | Lost device (use backups) | **Yes** |
| Smart card / certificate | Private key on a card | Deployment effort | Yes |

Any MFA is far better than none, but for admins and high-value accounts, use phishing-resistant methods.

## How TOTP works

The server and the app share a secret (usually shown as a QR code). Both compute an HMAC of the current 30-second time step and truncate it to 6 digits:

```python
import hmac, hashlib, struct, time

def hotp(secret, counter, digits=6):
    mac = hmac.new(secret, struct.pack(">Q", counter), hashlib.sha1).digest()
    offset = mac[-1] & 0x0F                                   # dynamic truncation (RFC 4226)
    code = (struct.unpack(">I", mac[offset:offset + 4])[0] & 0x7FFFFFFF) % 10**digits
    return str(code).zfill(digits)

def totp(secret, at, step=30, digits=6):
    return hotp(secret, int(at // step), digits)

secret = b"12345678901234567890"                             # the RFC 6238 test secret
print("RFC 6238 test vector at t=59:", totp(secret, 59, digits=8), "(expected 94287082)")

def verify(secret, code, now, window=1):                      # accept one step of clock drift either side
    return any(hmac.compare_digest(totp(secret, now + d * 30), code) for d in range(-window, window + 1))

now = 1_766_400_000
code = totp(secret, now)
print("code now:", code, "| valid now:", verify(secret, code, now), "| valid 2 minutes later:", verify(secret, code, now + 120))
```

```text
RFC 6238 test vector at t=59: 94287082 (expected 94287082)
code now: 653431 | valid now: True | valid 2 minutes later: False
```

TOTP proves possession of the secret, but the code works on **any** website the user types it into. A fake login page can relay it to the real site within the 30 seconds.

## Passkeys and FIDO2

**FIDO2** (WebAuthn in the browser plus CTAP for authenticators) uses **public-key cryptography**:

1. At registration, the authenticator (phone, laptop, security key) creates a key pair **for that website**. The site stores only the **public key**.
2. At login, the site sends a random **challenge**. The authenticator checks the **origin** (the real domain), asks the user to unlock (fingerprint, face or PIN), and signs the challenge with the private key.
3. The site verifies the signature with the stored public key.

There's no shared secret to steal from the server, nothing to type, and the browser won't sign for a look-alike domain. That's why FIDO2 is **phishing-resistant**. **Passkeys** are FIDO2 credentials that can sync between a user's devices (through Apple, Google or a password manager), solving the "lost device" problem; **device-bound** passkeys on hardware keys don't sync and suit admins.

## Rolling out MFA

- Start with admins, remote access and email, then everyone.
- Use **number matching** and show location and app in push requests; alert on repeated denials.
- Plan **recovery** carefully: account recovery is often the weakest link (attackers call the help desk). Verify identity strongly before resetting MFA.
- Keep at least two authenticators registered per user.

## Common mistakes

- **SMS for admin accounts.**
- **Push approvals without number matching**, inviting fatigue attacks.
- **Weak help-desk recovery** that bypasses MFA.
- **Exempting "legacy" protocols** (IMAP, POP, basic auth) that don't support MFA.
- **Only one registered authenticator**, leading to lockouts and insecure workarounds.

## Try it

An attacker sends a user to `rnicrosoft-login.com`, which relays everything to the real site. Which MFA methods still protect the user?

Possible answer: SMS, email and TOTP codes and plain push approvals all fail, because the user can type or approve them for the fake site's session. A passkey or security key protects them, because the browser binds the signature to the real origin and won't use the credential on the look-alike domain.

## Summary

- MFA blocks most password-only attacks, but SMS, TOTP and push can be phished or abused.
- TOTP computes an HMAC of the time step from a shared secret.
- Passkeys and FIDO2 sign an origin-bound challenge with a private key, making them phishing-resistant; plan rollout and recovery carefully.

## Key terms

- **TOTP:** Time-based one-time password.
- **MFA fatigue:** Spamming push requests until a user approves.
- **FIDO2 / WebAuthn:** Standards for public-key authentication on the web.
- **Passkey:** A FIDO2 credential, often synced across a user's devices.
- **Phishing-resistant MFA:** Authentication that can't be relayed through a fake site.
