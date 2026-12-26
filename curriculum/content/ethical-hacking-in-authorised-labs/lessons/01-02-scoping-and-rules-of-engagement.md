---
title: Scoping and rules of engagement
module: 1
position: 2
minutes: 35
objectives:
  - Define scope and objectives
  - Write rules of engagement
  - Handle sensitive data safely
skills: [pentest-planning]
sources:
  - title: "PTES: Pre-engagement interactions"
    url: https://www.pentest-standard.org/index.php/Pre-engagement
  - title: "AWS: Penetration testing policy"
    url: https://aws.amazon.com/security/penetration-testing/
  - title: "NCSC: Penetration testing guidance"
    url: https://www.ncsc.gov.uk/guidance/penetration-testing
---

## Why this matters

Most penetration test disasters aren't technical: a tester scans an IP range that belongs to someone else, crashes a production system during business hours, or the client is surprised by a phishing email to their CEO. A clear **scope** and **rules of engagement** (RoE) prevent this. They protect the client, the tester and third parties, and they make the test useful by focusing it on what the organisation actually needs to know.

## Scope and objectives

Start from the client's questions, not from tools:

- **Objectives**: "Can an outsider reach customer data?", "Can a normal employee become domain admin?", "Is the new mobile API safe to launch?"
- **In scope**: exact IP ranges, hostnames, URLs, applications, user roles, wireless networks, buildings.
- **Out of scope**: production databases, third-party SaaS, partner networks, specific fragile systems.
- **Type and knowledge**: external or internal, black, grey or white box, credentials provided.
- **Time window**: dates, hours, blackout periods (month-end, releases).

## Rules of engagement

| Topic | Examples |
|---|---|
| Allowed techniques | Scanning, exploitation of non-destructive issues, password guessing limits, social engineering yes/no |
| Prohibited | Denial of service, data deletion, changing production data, physical damage |
| Data handling | Don't download real personal data; prove access with a screenshot of a record count; encrypt evidence; delete after N days |
| Communication | Daily status, emergency contacts on both sides, a stop word |
| Critical findings | Report immediately (for example exposed credentials or signs of a real attacker already present) |
| Source addresses | The tester's IPs, so defenders can tell test traffic from real attacks |
| Legal | Signed authorisation letter ("get out of jail" letter) carried during physical tests |

## Checking targets against scope

Scope mistakes happen when a hostname resolves to an unexpected address or a range contains excluded hosts. Automate the check before every scan:

```python
import ipaddress
scope = [ipaddress.ip_network(n) for n in ["10.20.0.0/24", "10.20.5.0/26", "203.0.113.16/29"]]
excluded = [ipaddress.ip_network(n) for n in ["10.20.0.1/32", "10.20.5.10/31"]]       # core router, fragile PLCs
candidates = {"web01 (DNS)": "10.20.0.15", "router": "10.20.0.1", "plc-a": "10.20.5.11",
              "vpn.example.com (DNS)": "203.0.113.18", "mail.example.com (DNS)": "198.51.100.25", "printer": "10.20.6.40"}

def check(ip):
    a = ipaddress.ip_address(ip)
    if any(a in n for n in excluded): return "EXCLUDED - do not touch"
    if any(a in n for n in scope): return "in scope"
    return "OUT OF SCOPE - ask the client"
for name, ip in candidates.items():
    print(f"{name:24} {ip:15} {check(ip)}")
print("addresses in scope:", sum(n.num_addresses for n in scope) - sum(n.num_addresses for n in excluded))
```

```text
web01 (DNS)              10.20.0.15      in scope
router                   10.20.0.1       EXCLUDED - do not touch
plc-a                    10.20.5.11      EXCLUDED - do not touch
vpn.example.com (DNS)    203.0.113.18    in scope
mail.example.com (DNS)   198.51.100.25   OUT OF SCOPE - ask the client
printer                  10.20.6.40      OUT OF SCOPE - ask the client
addresses in scope: 325
```

`mail.example.com` resolves outside the agreed ranges, perhaps because the client's mail is hosted by a provider. It must not be tested until the client confirms it's theirs and the provider allows it; the printer sits on a subnet nobody listed, so it needs the same question. Many cloud providers publish testing policies (AWS allows many services without prior approval but forbids denial of service; others differ), so check them every time.

## Handling sensitive data

You will likely see passwords, personal data and confidential documents. Minimise: collect only what proves the finding; redact in reports; store evidence encrypted on test machines; never use client credentials outside the test; securely delete at the agreed time and confirm it in writing.

## Common mistakes

- **Vague scope** such as "our website".
- **Testing what DNS resolves to** without checking ownership.
- **No emergency contact or stop procedure.**
- **Collecting real personal data** as proof.
- **Forgetting third-party approvals.**

## Try it

A hospital asks for an external test of "everything on the internet" before a regulator visit next month. Draft five scope or RoE questions you would ask.

Possible answer: (1) which domains and IP ranges do you own or control, and which services are hosted by third parties (cloud, SaaS, the patient portal vendor)? (2) are any systems life-critical or fragile, to be excluded or tested only out of hours? (3) is password guessing allowed, with what lockout limits? (4) who are the emergency contacts 24/7, and what's the stop word? (5) how must patient data be handled if we gain access (prove with record counts only, no downloads)? Also: test dates, source IPs to whitelist or monitor, and whether the security team should know (detection test or not).

## Summary

- Scope starts from the client's objectives and lists exactly what's in and out, the test type and time window.
- Rules of engagement set allowed and forbidden techniques, data handling, communication and critical-finding procedures.
- Verify every target against scope, check third-party policies, and minimise and protect sensitive data.

## Key terms

- **Scope:** The systems and activities a test covers.
- **Rules of engagement:** Agreed rules for how the test is carried out.
- **Authorisation letter:** Signed permission to carry during the test.
- **Stop word:** An agreed signal to halt testing immediately.
- **Critical finding:** An issue reported immediately rather than at the end.
