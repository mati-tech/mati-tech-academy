---
title: Identity attacks
module: 6
position: 1
minutes: 30
objectives:
  - Recognise phishing, credential stuffing, MFA fatigue and token theft
  - Describe directory attacks such as Kerberoasting
  - Detect attacks in sign-in logs
skills: [identity-security-operations]
sources:
  - title: "MITRE ATT&CK: Valid Accounts (T1078)"
    url: https://attack.mitre.org/techniques/T1078/
  - title: "MITRE ATT&CK: Kerberoasting (T1558.003)"
    url: https://attack.mitre.org/techniques/T1558/003/
  - title: "MITRE ATT&CK: Multi-Factor Authentication Request Generation (T1621)"
    url: https://attack.mitre.org/techniques/T1621/
---

## Why this matters

Attackers prefer to **log in** rather than break in: valid accounts look like normal users and bypass many defences. Knowing the main identity attack techniques, and what they look like in logs, is how defenders catch them early.

## Getting credentials

| Attack | How it works | Key defences |
|---|---|---|
| **Phishing** | Fake login page captures passwords | Phishing-resistant MFA, user reporting, email filtering |
| **Adversary-in-the-middle (AiTM) phishing** | Proxy relays login and MFA, steals the **session cookie** | Passkeys/FIDO2, token binding, device compliance checks |
| **Credential stuffing** | Breached username–password pairs from other sites | MFA, breached-password checks, bot detection |
| **Password spraying** | A few common passwords against many accounts | Blocklists, smart lockout, detection across accounts |
| **MFA fatigue** | Repeated push prompts until approved | Number matching, rate limits, alerting on denials |
| **Help-desk social engineering** | Caller impersonates staff to reset password or MFA | Strong caller verification, call-back, manager approval |
| **Consent phishing** | User grants a malicious OAuth app access to mailbox or files | Admin consent workflow, app governance |
| **Token theft** | Stealing session cookies or refresh tokens from a device (infostealer malware) | Short token lifetimes, device-bound tokens, revoke on risk |

## Inside the network: directory attacks

- **Kerberoasting**: any domain user can request service tickets for accounts with a service principal name (SPN). Tickets are encrypted with the service account's password hash, so attackers crack weak service account passwords offline. Defence: long random passwords or **gMSA** managed accounts, AES encryption, alert on bulk ticket requests.
- **Pass-the-hash / pass-the-ticket**: reusing stolen NTLM hashes or Kerberos tickets from memory without knowing the password. Defence: tiering, Credential Guard, no admin logons on workstations.
- **DCSync**: an attacker with replication rights asks a domain controller for all password hashes. Defence: protect who has those rights; alert on replication from non-DCs.
- **Golden ticket**: forging Kerberos tickets with the stolen `krbtgt` key, giving persistent domain access. Recovery requires resetting `krbtgt` twice.

## Detecting attacks in sign-in logs

```python
from collections import Counter, defaultdict

logs = [  # (time, user, ip, country, result)
    ("09:00", "anna", "10.0.0.5", "RU", "success"),
    ("09:01", "oleg", "203.0.113.9", "NL", "fail"), ("09:01", "maria", "203.0.113.9", "NL", "fail"),
    ("09:01", "ivan", "203.0.113.9", "NL", "fail"), ("09:02", "petr", "203.0.113.9", "NL", "fail"),
    ("09:02", "olga", "203.0.113.9", "NL", "success"),
    ("09:05", "anna", "198.51.100.7", "BR", "success"),
    ("09:10", "dima", "10.0.0.8", "RU", "mfa_denied"), ("09:11", "dima", "10.0.0.8", "RU", "mfa_denied"),
    ("09:11", "dima", "10.0.0.8", "RU", "mfa_denied"), ("09:12", "dima", "10.0.0.8", "RU", "success"),
]

def minutes(t): h, m = map(int, t.split(":")); return h * 60 + m

users_per_ip = defaultdict(set)
for t, u, ip, c, r in logs:
    if r == "fail": users_per_ip[ip].add(u)
for ip, users in users_per_ip.items():
    if len(users) >= 4:
        hits = [u for t, u, i, c, r in logs if i == ip and r == "success"]
        print(f"SPRAY: {ip} failed for {len(users)} accounts; succeeded for {hits} -> reset and investigate")

last = {}
for t, u, ip, c, r in logs:
    if r == "success":
        if u in last and last[u][1] != c and minutes(t) - minutes(last[u][0]) < 60:
            print(f"IMPOSSIBLE TRAVEL: {u} {last[u][1]} -> {c} in {minutes(t) - minutes(last[u][0])} min")
        last[u] = (t, c)

denials = Counter(u for t, u, ip, c, r in logs if r == "mfa_denied")
for u, n in denials.items():
    if n >= 3 and any(x[1] == u and x[4] == "success" for x in logs):
        print(f"MFA FATIGUE: {u} denied {n} prompts, then approved -> revoke sessions, contact user")
```

```text
SPRAY: 203.0.113.9 failed for 4 accounts; succeeded for ['olga'] -> reset and investigate
IMPOSSIBLE TRAVEL: anna RU -> BR in 5 min
MFA FATIGUE: dima denied 3 prompts, then approved -> revoke sessions, contact user
```

Real platforms (Entra ID Protection, Okta ThreatInsight, a SIEM) compute these signals at scale, but the logic is the same. **Respond** to a compromised account by revoking sessions and refresh tokens, resetting credentials and MFA methods, checking for new mailbox rules, OAuth consents and MFA devices the attacker added, and reviewing what the account accessed.

## Common mistakes

- **Resetting only the password** after compromise, leaving stolen tokens and attacker-added MFA devices working.
- **Alerting only on failed logins**, missing successful logins from unusual places.
- **Weak service account passwords**, inviting Kerberoasting.
- **Users can consent to any OAuth app.**
- **No baseline** of normal sign-in behaviour.

## Try it

A user reports approving an MFA prompt they didn't expect. List your first five response steps.

Possible answer: (1) revoke all the user's sessions and refresh tokens; (2) reset the password and review registered MFA methods, removing unknown ones; (3) check sign-in logs for the source IP, location and what was accessed; (4) look for persistence: mailbox forwarding rules, new OAuth app consents, new devices; (5) search for the same IP or pattern against other accounts, then switch the user to number matching or a passkey.

## Summary

- Attackers steal credentials by phishing, AiTM proxies, stuffing, spraying, MFA fatigue, help-desk tricks, consent phishing and token theft.
- Inside AD, Kerberoasting, pass-the-hash, DCSync and golden tickets target the directory itself.
- Detect spraying, impossible travel and MFA fatigue in sign-in logs, and respond by revoking tokens and removing persistence, not just resetting passwords.

## Key terms

- **Adversary-in-the-middle (AiTM):** Phishing that proxies the real site to steal session cookies.
- **Kerberoasting:** Cracking service account passwords from Kerberos service tickets.
- **Pass-the-hash:** Authenticating with a stolen password hash.
- **Impossible travel:** Sign-ins from distant places too close in time.
- **Consent phishing:** Tricking users into granting OAuth access to a malicious app.
- **Infostealer:** Malware that steals saved passwords and session tokens.
