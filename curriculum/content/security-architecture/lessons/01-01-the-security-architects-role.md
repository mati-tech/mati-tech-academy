---
title: The security architect's role
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Describe what security architects do
  - Explain how security architecture relates to enterprise and solution architecture
  - Identify architecture-level security decisions
skills: [security-architecture-design, security-architecture-assurance]
sources:
  - title: "NIST SP 800-160 Vol. 1 Rev. 1: Engineering trustworthy secure systems"
    url: https://csrc.nist.gov/pubs/sp/800/160/v1/r1/final
  - title: "The SABSA Institute: SABSA framework"
    url: https://sabsa.org/
  - title: "UK NCSC: Secure design principles"
    url: https://www.ncsc.gov.uk/collection/cyber-security-design-principles
---

## Why this matters

Many serious breaches trace back to architecture, not a single bug: a flat network that let ransomware spread from one laptop to every server, a shared service account with access to everything, an S3 bucket design that made public exposure easy, an identity provider that became a single key to the kingdom. Fixing these after the fact is slow and expensive. **Security architects** make sure systems are designed so that attacks are hard, contained when they succeed, detected quickly and recoverable.

## What security architects do

- **Shape designs** of new systems and changes: threat models, security requirements, control choices, reviews (module 5).
- **Define reference architectures and patterns** teams can reuse: standard identity integration, secure landing zones, logging pipelines.
- **Set security architecture direction**: zero trust roadmap, segmentation strategy, key management platform, retiring insecure legacy.
- **Translate risk and compliance into design**: from risk assessments, laws (152-FZ, GDPR), standards (ISO 27001, PCI DSS, FSTEC requirements) to concrete controls.
- **Advise and teach**: security champions, engineers, solution architects.

They sit between the CISO and GRC function (risk appetite, policy; see the GRC course), solution and enterprise architects (overall design), and engineering and operations teams (implementation, security operations).

## Architecture-level decisions

Some security decisions are architectural: hard to change later and affecting many systems.

- Where trust boundaries are and how they're enforced (segmentation, gateways).
- How identities are managed and authenticated (one IdP? phishing-resistant MFA? workload identity?).
- How data is encrypted and who controls the keys.
- How privileged access works.
- How logs and telemetry are collected and protected.
- How systems recover after compromise.
- Which third parties are trusted with what.

Others are implementation details (a specific library, a firewall rule) that teams can decide within the patterns. Like other architects, security architects focus on the one-way doors (Solutions Architecture lesson 1.3).

## The architect's mindset

- **Assume breach**: design so that one compromised component doesn't mean total compromise.
- **Think like an attacker**: what's the shortest path from the internet to the crown jewels?
- **Enable, don't just block**: secure paved roads beat lists of prohibitions.
- **Balance**: security, usability, cost and speed; explain trade-offs in business terms.
- **Evidence**: incidents, threat intelligence, test results guide priorities.

## Common mistakes

- **Security reviews only at the end**, when the design can't change.
- **Control checklists** applied without understanding the system.
- **Ignoring usability**, so users bypass controls.
- **Point solutions** (another tool) instead of architectural fixes.
- **No reusable patterns**, so every team reinvents security.

## Try it

A company's ransomware incident spread from a phishing email on one laptop to 300 servers in two hours. List three architectural weaknesses this suggests and the architectural responses.

Possible answer: (1) flat network allowing workstations to reach servers' management ports (SMB/RDP) → segmentation with zones and conduits, only necessary flows allowed (lesson 2.3); (2) privileged credentials usable everywhere, for example domain admins logging on to workstations → tiered administration and privileged access workstations, LAPS, just-in-time admin (lesson 2.1); (3) backups reachable and deletable with the same credentials → isolated, immutable backups with separate identities (lesson 4.2). Plus detection architecture to spot lateral movement early (lesson 4.1).

## Summary

- Security architects design systems so attacks are hard, contained, detected and recoverable, through designs, reference architectures, direction, translating risk into controls, and teaching.
- Architecture-level security decisions include trust boundaries, identity, keys, privileged access, telemetry, recovery and third-party trust.
- The mindset: assume breach, think like an attacker, enable rather than block, balance trade-offs and follow evidence.

## Key terms

- **Security architecture:** The design of security controls and their relationships across systems.
- **Trust boundary:** Where data or control crosses between different trust levels.
- **Assume breach:** Designing as if some components are already compromised.
- **Reference architecture:** A reusable, approved design for a common need.
- **Crown jewels:** The most valuable assets an attacker would target.
