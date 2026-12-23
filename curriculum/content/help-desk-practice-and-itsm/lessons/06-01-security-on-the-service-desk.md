---
title: Security on the service desk
module: 6
position: 1
minutes: 30
objectives:
  - Verify identity before helping
  - Recognise social engineering
  - Handle security incidents and data
skills: [service-desk-operations]
sources:
  - title: "CISA: Avoiding social engineering and phishing attacks"
    url: https://www.cisa.gov/news-events/news/avoiding-social-engineering-and-phishing-attacks
  - title: "MGM Resorts 2023 incident (help desk social engineering), Wikipedia: Scattered Spider"
    url: https://en.wikipedia.org/wiki/Scattered_Spider
  - title: "NIST SP 800-63B: identity proofing and account recovery"
    url: https://pages.nist.gov/800-63-4/sp800-63b.html
---

## Why this matters

The service desk can reset passwords, re-register MFA and grant access: exactly what attackers want. Groups such as Scattered Spider have breached large companies (MGM Resorts in 2023 among them) mainly by calling help desks, impersonating employees and talking agents into resetting credentials. A friendly, helpful desk without strong verification is a security hole.

## Identity verification

Before resetting passwords, MFA or granting access:

- **Don't rely on information attackers can find**: name, employee ID, manager's name, date of birth and job title are often on LinkedIn or in leaks.
- **Use strong methods**: a push or code to an already-registered MFA device; a **callback** to the phone number in the HR directory (not the one the caller gives); verification by the user's manager through a known channel; in-person with ID for high-risk cases.
- **Higher risk, stronger checks**: MFA re-registration and privileged accounts need more than a standard password reset.
- **Self-service with MFA** removes most risky resets from the phone queue.
- **Pressure is a red flag**: "I'm the CFO, I'm boarding a plane, do it now" is a classic script. Policy protects agents: nobody gets punished for following verification rules, even with senior staff.

## Social engineering signs

| Technique | Example |
|---|---|
| Pretexting | "I'm from the audit team, I need access to the finance share today" |
| Urgency and authority | "The director will be furious if this isn't fixed in 5 minutes" |
| Vishing / smishing | Calls or SMS pretending to be IT, the bank or a vendor |
| MFA fatigue | Repeated push requests until the user approves |
| Callback phishing | Email asks the user to call a "support number" that leads to the attacker |
| Internal impersonation | "Hi, it's Ivan from IT, I need your code to finish the update" |

Users should know: IT never asks for their password or MFA codes, and never asks them to install remote tools via an unsolicited call (lesson 3.2).

## When something looks like a security incident

- Phishing reports, suspicious logins, malware alerts, lost devices, unexpected MFA prompts: **don't investigate alone or tip off attackers**. Follow the runbook: gather facts, escalate to the security team (SOC), preserve evidence (don't wipe the laptop), and take immediate containment steps if authorised (disable account, isolate device, remote lock).
- **Lost or stolen device**: lock or wipe via MDM, revoke sessions, change passwords, record serial numbers.
- Treat security tickets as **restricted** (limited visibility).

## Handling data

- Don't put passwords, personal data or medical information in ticket text; use secure fields or attachments with restricted access.
- Follow retention rules and privacy law (GDPR, 152-FZ) for recordings and screenshots.
- Use least-privilege admin tools; log administrative actions.

## Common mistakes

- **Verifying with publicly available details.**
- **Giving in to urgency or seniority.**
- **Resetting MFA by phone** without strong checks.
- **Wiping a compromised device** before security sees it.
- **Sensitive data in ticket descriptions.**

## Try it

A caller says: "I'm Olga from Sales, I've got a new phone and need my MFA reset now, my manager Sergey approved it." Write your process.

Possible answer: explain the MFA reset policy politely; look up Olga in the directory and call her back on the HR-listed number (not the one she called from), or ask her to come in person with ID or use the self-service recovery flow; confirm with Sergey through a known channel (directory phone or Teams, not a number the caller provides); only then reset MFA and revoke existing sessions; record verification steps in the ticket; if verification fails or the caller pushes back aggressively, stop and report to security as a possible social engineering attempt.

## Summary

- The service desk is a prime social engineering target; verify identity with strong methods (registered MFA, callbacks to directory numbers, managers via known channels).
- Recognise pretexting, urgency, vishing, MFA fatigue and callback phishing, and back agents who follow policy.
- Escalate security incidents without tipping off attackers, preserve evidence and keep sensitive data out of tickets.

## Key terms

- **Social engineering:** Manipulating people into giving access or information.
- **Pretexting:** Using a fabricated story to gain trust.
- **Vishing:** Voice phishing over the phone.
- **Callback verification:** Calling a user back on a number from a trusted directory.
- **MFA fatigue:** Flooding a user with MFA prompts until they approve one.
