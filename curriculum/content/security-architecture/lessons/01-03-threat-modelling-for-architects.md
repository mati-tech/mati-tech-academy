---
title: Threat modelling for architects
module: 1
position: 3
minutes: 40
objectives:
  - Model systems with data flows and trust boundaries
  - Use STRIDE, attack trees and ATT&CK
  - Prioritise threats and mitigations
skills: [security-architecture-design]
sources:
  - title: "Threat Modeling Manifesto"
    url: https://www.threatmodelingmanifesto.org/
  - title: "MITRE ATT&CK"
    url: https://attack.mitre.org/
  - title: "Adam Shostack: Threat Modeling: Designing for Security"
    url: https://shostack.org/books/threat-modeling-book
---

## Why this matters

Threat modelling is how security architects find problems on the whiteboard instead of in an incident report. It structures the question "what can go wrong?" so that a team can analyse a design systematically, decide what to do about each important threat, and leave a record others can review. It works at every scale, from a single API to a whole company's architecture.

## The four questions

The Threat Modeling Manifesto's questions: **What are we working on? What can go wrong? What are we going to do about it? Did we do a good enough job?**

1. **Model the system**: a data flow diagram with external entities (users, partners), processes (services), data stores, data flows and **trust boundaries** (internet/DMZ, app/database, your cloud account/a SaaS).
2. **Find threats**: apply STRIDE to each element and flow (the Solutions Architecture course lesson 4.1 has the table), use attack trees for important goals, and use **MITRE ATT&CK** to check realistic attacker techniques (initial access, privilege escalation, lateral movement, exfiltration).
3. **Decide**: mitigate, eliminate, transfer or accept each threat, with owners.
4. **Validate**: did we cover the important parts? Do tests confirm the mitigations?

## Attack trees

An **attack tree** decomposes an attacker goal into alternative (OR) and required (AND) steps. Rough estimates show the cheapest paths, which are the ones attackers use:

```python
tree = ("OR", "Steal customer database", [
    ("AND", "Via compromised admin account", [
        ("LEAF", "Phish an admin's credentials", 0.30),
        ("LEAF", "Bypass MFA (no phishing-resistant MFA)", 0.40),
        ("LEAF", "Reach database from admin network", 0.80)]),
    ("AND", "Via web application", [
        ("LEAF", "Find SQL injection or IDOR in API", 0.15),
        ("LEAF", "Exfiltrate without detection", 0.60)]),
    ("LEAF", "Download an exposed database backup from storage", 0.05),
    ("AND", "Via supplier with VPN access", [
        ("LEAF", "Compromise the supplier", 0.20),
        ("LEAF", "Use their VPN access to reach the database", 0.70)]),
])

def p(node):
    kind = node[0]
    if kind == "LEAF": return node[2]
    probs = [p(c) for c in node[2]]
    if kind == "AND":
        out = 1.0
        for x in probs: out *= x
        return out
    out = 1.0
    for x in probs: out *= 1 - x                       # OR: at least one path succeeds (assumes independence)
    return 1 - out

def show(node, depth=0):
    label = node[1]
    print(f"{'  ' * depth}{node[0]:4} {label:52} {p(node):5.1%}")
    if node[0] != "LEAF":
        for c in node[2]: show(c, depth + 1)
show(tree)
```

```text
OR   Steal customer database                              32.8%
  AND  Via compromised admin account                         9.6%
    LEAF Phish an admin's credentials                         30.0%
    LEAF Bypass MFA (no phishing-resistant MFA)               40.0%
    LEAF Reach database from admin network                    80.0%
  AND  Via web application                                   9.0%
    LEAF Find SQL injection or IDOR in API                    15.0%
    LEAF Exfiltrate without detection                         60.0%
  LEAF Download an exposed database backup from storage      5.0%
  AND  Via supplier with VPN access                         14.0%
    LEAF Compromise the supplier                              20.0%
    LEAF Use their VPN access to reach the database           70.0%
```

The numbers are rough judgements (per year, given current controls), and independence is a simplification, but the structure is valuable: the supplier path is the most likely (14%), with the admin and web paths close behind (about 9–10% each), and together they give roughly a one-in-three chance a year. Restricting the supplier's VPN access to only what they need would cut the biggest path; phishing-resistant MFA would nearly remove the admin path; the web path needs both secure coding and better exfiltration detection. No single fix is enough, which is the case for defence in depth.

## Prioritising

Rate threats by likelihood and impact (or with DREAD-style factors, or quantitatively as in the GRC course lesson 2.1), focus on threats against the **crown jewels** and across **trust boundaries**, and favour mitigations that address several threats at once (strong identity, segmentation). Record decisions in the threat model and turn mitigations into backlog items with owners.

## Making it routine

- Threat model at design time for new systems and significant changes; revisit when the design changes.
- Keep models lightweight: a diagram and a table in the design document often suffice.
- Include developers, operations and product: they know how the system really works.
- Use tools if helpful (OWASP Threat Dragon, Microsoft Threat Modeling Tool, threat modelling as code such as pytm), but the conversation matters more than the tool.

## Common mistakes

- **Modelling the ideal design**, not the real one.
- **Endless threat lists** without decisions.
- **Ignoring insiders and suppliers.**
- **Only technical threats**, forgetting business logic abuse (refund fraud, coupon abuse).
- **One-off exercises** never updated.

## Try it

Draw (in words) a data flow diagram for a mobile banking app's "transfer money" feature and list five threats with mitigations.

Possible answer: elements: customer, mobile app, API gateway, transfer service, core banking system, fraud service, notification service, audit log; trust boundaries: device/internet, internet/bank DMZ, bank/core banking. Threats: (S) account takeover with stolen credentials → device binding, biometrics, risk-based authentication; (T) tampering with amount or recipient in transit → TLS with certificate pinning, server-side validation, transaction signing; (R) customer denies a transfer → signed, tamper-evident audit log; (I) leakage of account data from the app → no sensitive data cached, secure storage; (E) user transfers from someone else's account by changing an ID (IDOR) → authorisation check on every request tying accounts to the authenticated user. Also DoS on the transfer API → rate limiting.

## Summary

- Threat modelling answers four questions: what are we building, what can go wrong, what will we do, did we do enough.
- Model data flows and trust boundaries, find threats with STRIDE, attack trees and ATT&CK, and focus on the cheapest attacker paths to crown jewels.
- Prioritise, decide and track mitigations, and make lightweight threat modelling a routine part of design.

## Key terms

- **Data flow diagram:** A model of entities, processes, stores, flows and trust boundaries.
- **STRIDE:** Spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege.
- **Attack tree:** A tree of attacker goals and the steps to reach them.
- **MITRE ATT&CK:** A knowledge base of real attacker tactics and techniques.
- **Mitigation:** A control that reduces a threat's likelihood or impact.
