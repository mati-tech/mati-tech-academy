---
title: What ethical hacking is
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Describe the role of penetration testing
  - Explain the law and authorisation
  - Distinguish test types
skills: [pentest-planning]
sources:
  - title: "NIST SP 800-115: Technical guide to information security testing and assessment"
    url: https://csrc.nist.gov/pubs/sp/800/115/final
  - title: "UK Computer Misuse Act 1990"
    url: https://www.legislation.gov.uk/ukpga/1990/18/contents
  - title: "US Department of Justice: Policy on charging under the Computer Fraud and Abuse Act"
    url: https://www.justice.gov/opa/pr/department-justice-announces-new-policy-charging-cases-under-computer-fraud-and-abuse-act
---

## Why this matters

Organisations can't defend what they haven't tested. Firewalls, patches and policies look fine on paper until someone tries to get past them. **Ethical hackers** (penetration testers, red teamers) are hired to attack systems the way a real adversary would, **with permission**, so weaknesses are found and fixed before criminals find them. The skills are the same as an attacker's; what makes the work ethical and legal is **authorisation, scope and the purpose of improving security**.

## What penetration testers do

A penetration test is a time-boxed, authorised attempt to find and demonstrate security weaknesses, followed by a report that helps the organisation fix them. Related activities:

| Activity | Goal | Typical depth |
|---|---|---|
| **Vulnerability scan** | List known weaknesses automatically | Broad, shallow, frequent |
| **Penetration test** | Find and safely prove exploitable weaknesses in a scope | Deeper, manual, periodic |
| **Red team exercise** | Test detection and response against realistic goals ("reach the payment database undetected") | Narrow, stealthy, long |
| **Purple team** | Attackers and defenders work together to improve detections | Collaborative |
| **Bug bounty** | Public researchers report issues under published rules | Varies |

Tests are also classified by knowledge given: **black box** (nothing), **grey box** (some, such as a user account) and **white box** (full source and architecture access).

## Law and authorisation

Accessing computers without permission is a crime almost everywhere: the UK Computer Misuse Act, the US Computer Fraud and Abuse Act, Russia's Criminal Code articles 272–274, and similar laws. "I was only testing" is not a defence. Before any testing you need:

- **Written authorisation** from someone who has the authority to grant it (the system owner, not just an employee who likes the idea).
- **Clear scope**: exactly which systems, addresses, applications and techniques.
- **Third parties' consent** where their systems are involved (cloud providers' policies, hosting companies, SaaS vendors).
- **Protection for you and the client**: a contract, non-disclosure terms and agreed handling of data.

In this course, every hands-on step runs on **your own machine or lab** against targets you control. Never point these techniques at systems you don't own or haven't been explicitly authorised to test.

## A first, harmless look: what your own machine exposes

Attackers start by asking what a system offers to the network. You can ask the same question about your own computer. The example lists the TCP ports listening on this machine (from the Linux kernel's `/proc/net/tcp`, the same data `ss -ltn` reads) without sending a single packet:

```python
def listening_ports():
    ports = set()
    for path in ("/proc/net/tcp", "/proc/net/tcp6"):
        try:
            for line in open(path).read().splitlines()[1:]:
                fields = line.split()
                local, state = fields[1], fields[3]
                if state == "0A":                                  # 0A = LISTEN
                    addr, port = local.rsplit(":", 1)
                    scope = "loopback only" if addr in ("0100007F", "00000000000000000000000001000000") else "all interfaces" if set(addr) == {"0"} else "specific address"
                    ports.add((int(port, 16), scope))
        except FileNotFoundError:
            pass
    return sorted(ports)
import socket, threading
srv = socket.socket(); srv.bind(("127.0.0.1", 8765)); srv.listen()     # a test service we start ourselves
for port, scope in listening_ports():
    try: name = socket.getservbyport(port)
    except OSError: name = "?"
    print(f"port {port:<6} {scope:16} usual service: {name}")
srv.close()
```

```text
port 2024   all interfaces   usual service: ?
port 8765   loopback only    usual service: ?
port 35715  loopback only    usual service: ?
port 42727  loopback only    usual service: ?
```

Every listening port is a potential way in. Services bound to "loopback only" can't be reached from the network, while those on "all interfaces" can. Knowing your own exposure is the first step to reducing it.

## Ethics beyond the law

- **Do no harm**: avoid denial of service, data destruction and unnecessary access to personal data.
- **Confidentiality**: findings and client data are secret; store them encrypted, delete after the agreed period.
- **Honesty**: report what you found and didn't find; never exaggerate or hide mistakes (including if you broke something).
- **Responsible disclosure** for issues found outside a contract: report privately to the vendor and allow time to fix.

## Common mistakes

- **Testing without written permission**, or beyond scope.
- **Assuming a cloud or SaaS provider allows any testing.**
- **Running destructive tools on production** without agreement.
- **Keeping client data** after the engagement.
- **Treating a scanner report as a penetration test.**

## Try it

A friend who runs a small online shop says "sure, hack my site and tell me what you find" in a chat message. What do you need before you start?

Possible answer: written authorisation from the person who owns or legally controls the site, stating scope (which domains, IPs, whether the payment page is included), time window, allowed techniques (no denial of service), emergency contacts, and how data will be handled. Check the hosting provider's and any SaaS platform's testing policy (some forbid or require notice). Agree what happens if you find customer data. Only then test, preferably against a staging copy.

## Summary

- Ethical hacking finds and safely proves weaknesses so they can be fixed; it ranges from scans to red team and purple team work.
- Authorisation, scope and purpose separate ethical testing from crime; get them in writing from someone entitled to give them.
- Practise only on systems you own or are authorised to test, avoid harm, keep findings confidential and report honestly.

## Key terms

- **Penetration test:** An authorised, time-boxed attempt to find and demonstrate weaknesses.
- **Red team:** A goal-driven, often stealthy test of detection and response.
- **Black, grey and white box:** Tests with no, partial or full knowledge of the target.
- **Authorisation:** Written permission from someone entitled to give it.
- **Responsible disclosure:** Privately reporting a vulnerability so it can be fixed.
