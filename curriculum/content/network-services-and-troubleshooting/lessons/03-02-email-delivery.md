---
title: Email delivery
module: 3
position: 2
minutes: 40
objectives:
  - Explain SMTP and mail flow
  - Configure SPF, DKIM and DMARC
  - Troubleshoot delivery problems
skills: [core-network-services, network-troubleshooting]
sources:
  - title: "RFC 7208: Sender Policy Framework (SPF)"
    url: https://www.rfc-editor.org/rfc/rfc7208
  - title: "RFC 6376: DomainKeys Identified Mail (DKIM)"
    url: https://www.rfc-editor.org/rfc/rfc6376
  - title: "RFC 7489: DMARC"
    url: https://www.rfc-editor.org/rfc/rfc7489
  - title: "Google: Email sender guidelines"
    url: https://support.google.com/a/answer/81126
---

## Why this matters

Email is still how invoices, password resets, contracts and alerts travel. When it fails, it often fails silently: messages land in spam, bounce days later, or never arrive. Since 2024, large providers such as Gmail and Yahoo **require** SPF, DKIM and DMARC for bulk senders, and many others (including Mail.ru and Yandex) filter heavily on them. And because email is the main channel for phishing, the same records protect your domain from being spoofed.

## How mail flows

1. A user's client **submits** the message to the organisation's mail server (SMTP on port 587 with STARTTLS or 465 with implicit TLS, authenticated).
2. The server looks up the recipient domain's **MX records** (lesson 2.2) and connects to the highest-priority (lowest number) server on **port 25**.
3. The SMTP conversation: `EHLO`, `STARTTLS`, `MAIL FROM:<bounce address>` (the **envelope sender**), `RCPT TO:<recipient>`, `DATA`, then the message with headers (including the visible **From:**).
4. The receiving server checks reputation, SPF, DKIM and DMARC, scans content, and accepts (`250`), temporarily rejects (`4xx`, the sender retries for days), or permanently rejects (`5xx`, a bounce).
5. The recipient reads via IMAP, POP3, ActiveSync or webmail.

Each server adds a **Received:** header, so headers show the path and timing of a message.

## The three records

- **SPF** (TXT on the envelope sender's domain) lists servers allowed to send for it: `v=spf1 ip4:203.0.113.25 include:_spf.mailservice.example -all`. Results: pass, fail, softfail (`~all`), neutral, none, permerror (for example more than 10 DNS lookups).
- **DKIM** signs headers and body with a private key; the public key is published at `selector._domainkey.example.ru`. It survives forwarding (SPF doesn't).
- **DMARC** (TXT at `_dmarc.example.ru`) tells receivers what to do when neither SPF nor DKIM passes **in alignment** with the visible From: domain, and where to send reports: `v=DMARC1; p=quarantine; rua=mailto:dmarc@example.ru`. Roll out `p=none` (monitor) → `quarantine` → `reject`.

**Alignment** is the key idea: SPF and DKIM can pass for some other domain (a marketing platform's), but DMARC only counts a pass if that domain matches the From: domain (exactly in strict mode, or the same organisational domain in relaxed mode).

```python
import ipaddress

DNS_TXT = {
    "example.ru": "v=spf1 ip4:203.0.113.25 include:_spf.mailer.example -all",
    "_spf.mailer.example": "v=spf1 ip4:198.51.100.0/24 -all",
    "bounces.mailer.example": "v=spf1 ip4:198.51.100.0/24 -all",
    "_dmarc.example.ru": "v=DMARC1; p=reject; rua=mailto:dmarc@example.ru",
}

def spf(domain, ip, depth=0):
    record = DNS_TXT.get(domain)
    if not record: return "none"
    for term in record.split()[1:]:
        q = term[0] if term[0] in "+-~?" else "+"
        mech = term.lstrip("+-~?")
        hit = False
        if mech.startswith("ip4:"): hit = ipaddress.ip_address(ip) in ipaddress.ip_network(mech[4:])
        elif mech.startswith("include:"): hit = spf(mech[8:], ip, depth + 1) == "pass"
        elif mech == "all": hit = True
        if hit: return {"+": "pass", "-": "fail", "~": "softfail", "?": "neutral"}[q]
    return "neutral"

def org(d): return ".".join(d.split(".")[-2:])          # simplification of the public-suffix rule

def dmarc(header_from, envelope_from, ip, dkim_domain, dkim_ok):
    spf_res = spf(envelope_from, ip)
    spf_aligned = spf_res == "pass" and org(envelope_from) == org(header_from)
    dkim_aligned = dkim_ok and org(dkim_domain) == org(header_from)
    policy = DNS_TXT.get("_dmarc." + org(header_from), "").split("p=")[-1].split(";")[0] or "none"
    verdict = "pass" if (spf_aligned or dkim_aligned) else f"fail -> {policy}"
    return f"SPF {spf_res:8} (aligned {spf_aligned!s:5}) DKIM {('pass' if dkim_ok else 'fail'):4} d={dkim_domain:18} (aligned {dkim_aligned!s:5}) DMARC {verdict}"

cases = [
    ("our own server", "example.ru", "example.ru", "203.0.113.25", "example.ru", True),
    ("newsletter platform, signs as us", "example.ru", "bounces.mailer.example", "198.51.100.40", "example.ru", True),
    ("newsletter platform, own signature", "example.ru", "bounces.mailer.example", "198.51.100.40", "mailer.example", True),
    ("spoofer on a random server", "example.ru", "example.ru", "192.0.2.66", "example.ru", False),
]
for label, hfrom, efrom, ip, dkim_d, ok in cases:
    print(f"{label:36} {dmarc(hfrom, efrom, ip, dkim_d, ok)}")
```

```text
our own server                       SPF pass     (aligned True ) DKIM pass d=example.ru         (aligned True ) DMARC pass
newsletter platform, signs as us     SPF pass     (aligned False) DKIM pass d=example.ru         (aligned True ) DMARC pass
newsletter platform, own signature   SPF pass     (aligned False) DKIM pass d=mailer.example     (aligned False) DMARC fail -> reject
spoofer on a random server           SPF fail     (aligned False) DKIM fail d=example.ru         (aligned False) DMARC fail -> reject
```

The third case is the classic surprise: SPF and DKIM both pass, but for the platform's domain, not yours, so DMARC fails and, with `p=reject`, the newsletter is rejected. The fix is to set up the platform to sign with your domain (publish its DKIM key under your domain) or use a custom bounce domain under yours. DMARC aggregate reports (`rua`) show exactly which sources send as your domain and how they score, which is why you start with `p=none` and read them.

## Troubleshooting delivery

- **Read the bounce**: the SMTP code and text usually say it (`550 5.7.26 Unauthenticated email from example.ru is not accepted due to domain's DMARC policy`, `550 5.1.1 user unknown`, `452 4.2.2 mailbox full`, `421 4.7.0 try again later` (rate limit or greylisting)).
- **Read the headers** of a delivered message: `Authentication-Results:` shows spf/dkim/dmarc results; `Received:` lines show each hop and delay.
- **Check DNS**: `dig MX`, `dig TXT example.ru`, `dig TXT selector._domainkey.example.ru`, `dig TXT _dmarc.example.ru`, and the **PTR** (reverse DNS) of your sending IP, which should match the server's HELO name.
- **Check reputation**: blocklists (Spamhaus and others), provider postmaster tools (Google Postmaster Tools, Mail.ru Postmaster, Yandex Postoffice).
- **Check the queue** on your server (`postqueue -p` for Postfix, message trace in Exchange/Microsoft 365) and logs for deferred messages.
- **Test SMTP manually**: `openssl s_client -starttls smtp -connect mx1.example.ru:25` lets you type EHLO, MAIL FROM and RCPT TO and see responses.

## Common mistakes

- **Multiple SPF records** for one domain (only one is allowed; merge them) or more than 10 lookups.
- **Jumping to `p=reject`** without reading reports, breaking legitimate senders.
- **Third-party senders not aligned** with your domain.
- **Missing PTR** for the sending IP.
- **Open relays** that let anyone send through your server.

## Try it

After you publish `p=reject`, customers stop receiving invoices sent by your accounting system's cloud service, while normal staff email works. What happened and how do you fix it?

Possible answer: the cloud service sends with your domain in From: but its own envelope domain and its own DKIM signature, so neither SPF nor DKIM is aligned and DMARC now rejects. Check DMARC reports or a bounce/header for the failing source; configure the service to DKIM-sign with a selector under your domain (publish its key), or use an envelope domain under yours that's covered by SPF; temporarily return to `p=quarantine` if business impact is high; then re-enable reject after reports show alignment.

## Summary

- Mail is submitted on 587/465, relayed via MX lookup to port 25, and accepted, deferred (4xx) or rejected (5xx); Received headers trace the path.
- SPF authorises sending servers, DKIM signs messages, DMARC requires alignment with the From: domain and sets policy and reporting; roll out from p=none to reject.
- Troubleshoot with bounce codes, Authentication-Results headers, DNS records, PTR, reputation tools, queues and manual SMTP sessions.

## Key terms

- **MX record:** Mail servers for a domain.
- **Envelope sender / header From:** SMTP-level sender / visible sender address.
- **SPF / DKIM / DMARC:** Sender authorisation / message signature / alignment policy.
- **Alignment:** SPF or DKIM domain matching the From: domain.
- **Bounce (NDR):** A non-delivery report.
- **Open relay:** A server that relays mail for anyone.
