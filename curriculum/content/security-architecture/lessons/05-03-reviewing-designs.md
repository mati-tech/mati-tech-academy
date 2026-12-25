---
title: Reviewing designs
module: 5
position: 3
minutes: 35
objectives:
  - Run effective security design reviews
  - Score and prioritise findings
  - Handle exceptions and residual risk
skills: [security-architecture-assurance]
sources:
  - title: "OWASP Application Security Verification Standard"
    url: https://owasp.org/www-project-application-security-verification-standard/
  - title: "NIST SP 800-160 Vol. 1 Rev. 1: Engineering trustworthy secure systems"
    url: https://csrc.nist.gov/pubs/sp/800/160/v1/r1/final
  - title: "FIRST: CVSS v4.0 specification"
    url: https://www.first.org/cvss/v4-0/
---

## Why this matters

Design reviews are where security architects have the most leverage and where they can easily become a bottleneck. A good review finds the few issues that really matter, explains them so the team agrees, proposes practical fixes and records decisions. A bad one produces a long checklist of generic findings, arrives too late, and teaches teams to avoid security.

## A review process

1. **Triage**: not every change needs a full review. Use a short questionnaire (new internet exposure? new sensitive data? new third party? new authentication or crypto? critical system?) to decide between self-service (follow the reference architecture), a light review and a full review.
2. **Prepare**: read the design document, data flows, threat model if any; ask for missing information before the meeting.
3. **Review meeting**: walk through the architecture with the team; threat model together (lesson 1.3); check against principles, patterns and reference architectures.
4. **Findings**: each with a description, the risk in plain language, severity, recommended fix and alternatives.
5. **Decision**: approve, approve with conditions, or require changes; record exceptions with owners and expiry.
6. **Follow up**: verify fixes (tests, configuration checks, penetration testing for high-risk systems).

## Scoring findings

Simple, consistent scoring helps prioritise. One approach combines likelihood (exposure and ease of exploitation) with impact (data and business criticality):

```python
findings = [  # title, exposure (1 internal-only .. 3 internet), ease (1 hard .. 3 easy), impact (1 low .. 4 critical)
    ("Admin API reachable from the internet with password-only login", 3, 3, 4),
    ("Service-to-service calls without authentication inside the cluster", 1, 2, 3),
    ("Customer passport scans stored unencrypted in object storage (private bucket)", 2, 2, 4),
    ("Verbose error messages reveal framework versions", 3, 3, 1),
    ("No alerting on failed backup jobs", 1, 1, 3),
    ("Partner webhook signatures not verified", 3, 2, 3),
]
def severity(score):
    return "critical" if score >= 30 else "high" if score >= 18 else "medium" if score >= 8 else "low"
rows = sorted(((e * s * i, t) for t, e, s, i in findings), reverse=True)
for score, title in rows:
    print(f"{severity(score):8} {score:3}  {title}")
```

```text
critical  36  Admin API reachable from the internet with password-only login
high      18  Partner webhook signatures not verified
medium    16  Customer passport scans stored unencrypted in object storage (private bucket)
medium     9  Verbose error messages reveal framework versions
low        6  Service-to-service calls without authentication inside the cluster
low        3  No alerting on failed backup jobs
```

The scores are a starting point, not a verdict: the unencrypted passport scans come out only medium (16) because the bucket is private, but a reviewer may raise them to high because restricted data and legal obligations are involved; record why when you override a score.

CVSS is meant for vulnerabilities in specific products rather than design findings, but some organisations adapt it; whatever you use, apply it consistently and explain the reasoning in words, because scores alone don't persuade engineers.

## Writing good findings

- **Specific**: "The `/admin` API is exposed via the public load balancer and accepts password-only login" rather than "improve authentication".
- **Risk in business terms**: "An attacker who guesses or phishes one admin password can export all customer data."
- **Actionable**: concrete fix and alternatives ("move behind the identity-aware proxy with phishing-resistant MFA; or restrict to the VPN range as an interim step").
- **Proportionate**: don't bury critical findings among twenty low ones; put lows in an appendix.

## Exceptions and residual risk

Sometimes teams can't fix a finding before launch. Then: document the risk, compensating controls (extra monitoring, IP restrictions), an owner who accepts it at the right level (risk acceptance authority from the GRC function), and an expiry date with a follow-up. Track exceptions centrally; a growing pile is a signal for leadership.

## Scaling reviews

- Self-service checklists and reference architectures for common cases.
- Security champions in teams doing first-level reviews.
- Automation: policy as code, IaC scanning, architecture-as-code checks.
- Office hours and early involvement rather than formal gates late in projects.
- Metrics: time to review, findings by category (recurring categories suggest missing paved roads).

## Common mistakes

- **Reviewing at the end**, when changes are expensive.
- **Generic checklists** instead of thinking about the system.
- **Findings without fixes.**
- **Unlimited exceptions** with no expiry.
- **Becoming the bottleneck** for every small change.

## Try it

Rewrite this finding to make it useful: "Encryption is insufficient. Severity: high."

Possible answer: "Customer passport scans (restricted data) are stored in the `kyc-docs` bucket with only provider-managed default encryption and are readable by any service with the shared `app-storage` role (eight services). If any of those services is compromised, all scans can be downloaded. Severity: high (restricted data, broad access). Fix: encrypt scans at field/object level with a dedicated KMS key that only the KYC service can use, give other services tokens or redacted copies instead, and alert on bulk downloads. Interim: restrict bucket access to the KYC service's role."

## Summary

- Run reviews proportionately: triage, prepare, review with the team, write findings, decide and follow up.
- Score findings consistently by exposure, ease and impact, and explain them in specific, business-relevant, actionable language.
- Manage exceptions with compensating controls, owners and expiry, and scale reviews through self-service, champions, automation and early involvement.

## Key terms

- **Design review:** An assessment of a system's architecture for security risks.
- **Finding:** A documented weakness with risk, severity and recommendation.
- **Compensating control:** An alternative control reducing risk when the preferred one isn't possible.
- **Risk acceptance:** A formal decision by an authorised person to accept residual risk.
- **Security champion:** A team member who leads security practices in their team.
