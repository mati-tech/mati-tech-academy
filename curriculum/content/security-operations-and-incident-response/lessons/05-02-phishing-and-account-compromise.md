---
title: Phishing and account compromise
module: 5
position: 2
minutes: 30
objectives:
  - Analyse a phishing email
  - Respond to compromised accounts
  - Write a phishing playbook
skills: [incident-response-handling, security-investigation-forensics]
sources:
  - title: "CISA: Recognize and report phishing"
    url: https://www.cisa.gov/secure-our-world/recognize-and-report-phishing
  - title: "RFC 7489: DMARC"
    url: https://datatracker.ietf.org/doc/html/rfc7489
  - title: "Microsoft: Phishing investigation playbook"
    url: https://learn.microsoft.com/en-us/security/operations/incident-response-playbook-phishing
---

## Why this matters

Phishing is the most common SOC case: users report suspicious emails every day, and some of them click. A fast, repeatable process separates harmless spam from a campaign that has already compromised accounts, and limits the damage when someone has entered their password.

## Analysing a reported email

Look at the **headers**, not just what the email client shows:

- **From** vs **Return-Path** and **Reply-To**: mismatches are common in phishing.
- **Authentication-Results**: SPF (is the sending server allowed for the domain?), DKIM (is the signature valid?), DMARC (does the domain's policy pass, aligned with From?).
- **Received** chain: the actual sending servers and IPs.
- **Links**: the real URL behind the text; look-alike domains (`rnicrosoft`, `paypa1`), URL shorteners, newly registered domains.
- **Attachments**: macros, HTML attachments, archives with executables, ISO/IMG files. Analyse in a sandbox, never on your workstation.

```python
from email import message_from_string
from email.utils import parseaddr
import re

raw = """Return-Path: <bounce@mailer-88.example>
Authentication-Results: mx.company.example; spf=fail smtp.mailfrom=mailer-88.example; dkim=none; dmarc=fail header.from=company.example
Received: from vps-203-0-113-77.hosting.example (203.0.113.77) by mx.company.example
From: "IT Service Desk" <it-support@company.example>
Reply-To: helpdesk.reset@gmail-support.example
Subject: Your mailbox will be deleted today
Content-Type: text/html

<p>Your password expires today. <a href="http://company-example.login-verify.top/owa">Keep my password</a></p>
"""
msg = message_from_string(raw)
_, from_addr = parseaddr(msg["From"])
_, reply_to = parseaddr(msg["Reply-To"])
auth = msg["Authentication-Results"]
findings = []
if "dmarc=fail" in auth: findings.append("DMARC fails: From domain is spoofed")
if "spf=fail" in auth: findings.append("SPF fails for the envelope sender")
if reply_to and reply_to.split("@")[1] != from_addr.split("@")[1]: findings.append(f"Reply-To goes elsewhere ({reply_to})")
for url in re.findall(r'href="([^"]+)"', msg.get_payload()):
    host = url.split("/")[2]
    if not host.endswith("company.example"): findings.append(f"link points to {host}, not the company domain")
if re.search(r"(?i)deleted today|expires today|urgent", msg["Subject"] + msg.get_payload()): findings.append("urgency pressure")
print("From:", from_addr, "| sending IP:", re.search(r"\((\d+\.\d+\.\d+\.\d+)\)", msg["Received"]).group(1))
for f in findings: print(" -", f)
```

```text
From: it-support@company.example | sending IP: 203.0.113.77
 - DMARC fails: From domain is spoofed
 - SPF fails for the envelope sender
 - Reply-To goes elsewhere (helpdesk.reset@gmail-support.example)
 - link points to company-example.login-verify.top, not the company domain
 - urgency pressure
```

## Scoping a campaign

One report often means many recipients. Search mail logs for the same sender, subject, sending IP, URL or attachment hash; find who **received**, who **clicked** (proxy and DNS logs, URL rewriting logs), and who **entered credentials** or **ran the attachment** (EDR, sign-in logs right after the click). Then **purge** the emails from all mailboxes and **block** the sender, domain and URL.

## Responding to a compromised account

If someone entered a password (or approved an MFA prompt, or an AiTM proxy stole the session):

1. **Revoke sessions and refresh tokens**, reset the password, review and reset MFA methods.
2. **Check persistence**: mailbox forwarding and inbox rules (attackers hide replies), new MFA devices, OAuth app consents, delegated mailbox access, new devices.
3. **Review activity**: sign-ins (IPs, locations), emails sent (internal phishing, invoice fraud), files accessed or shared, admin actions.
4. **Notify** people the account emailed if fraud or phishing was sent; consider data breach duties.
5. **Hunt** for the same attacker IPs or patterns against other accounts.

Business email compromise often aims at **payment fraud**: changed bank details in an ongoing invoice thread. Warn finance immediately.

## The phishing playbook

A playbook turns this into steps analysts follow every time: intake (report button, automated parsing), triage (malicious, spam, safe), scoping, containment (purge, block, reset), user communication ("thanks for reporting", which encourages more reports), and closure with metrics (time to purge, click rate). Much of it can be automated (lesson 6.1).

## Common mistakes

- **Trusting the display name** and visible link text.
- **Analysing attachments on a work laptop.**
- **Resetting the password but leaving the session, inbox rules and attacker MFA device.**
- **Handling only the reporter's mailbox** instead of the whole campaign.
- **Scolding users who clicked**, which discourages reporting.

## Try it

A user reports they entered their password on a fake Microsoft 365 page 20 minutes ago and approved an MFA prompt. What do you do, in order?

Possible answer: revoke all sessions and refresh tokens and reset the password immediately; remove unknown MFA methods; check sign-ins since the click for new IPs or countries; look for new inbox or forwarding rules, OAuth consents and sent emails; purge the phishing email from all mailboxes and block the domain; search for other users who visited the URL; thank the user for reporting quickly.

## Summary

- Analyse phishing via headers (SPF, DKIM, DMARC, Return-Path, Reply-To, Received), real link targets and sandboxed attachments.
- Scope campaigns across all mailboxes, find clicks and credential entry, purge and block.
- For compromised accounts, revoke sessions, reset credentials and MFA, remove persistence, review activity and hunt for related compromises.

## Key terms

- **SPF / DKIM / DMARC:** Email authentication standards for sender servers, signatures and domain policy.
- **Business email compromise (BEC):** Fraud using a compromised or spoofed business mailbox.
- **Inbox rule:** A mailbox rule attackers use to hide or forward mail.
- **Email purge:** Removing a malicious message from all mailboxes.
- **Sandbox:** An isolated environment for analysing suspicious files.
