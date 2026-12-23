---
title: Policies, standards and procedures
module: 3
position: 1
minutes: 35
objectives:
  - Write a clear policy hierarchy
  - Handle exceptions
  - Keep documents current
skills: [security-governance-policy]
sources:
  - title: "SANS: Information security policy templates"
    url: https://www.sans.org/information-security-policy/
  - title: "ISO/IEC 27002:2022 control 5.1: Policies for information security"
    url: https://www.iso.org/standard/75652.html
  - title: "UK NCSC: Cyber Essentials and guidance for small organisations"
    url: https://www.ncsc.gov.uk/collection/small-business-guide
---

## Why this matters

Policies are how leadership's decisions reach thousands of daily actions: how passwords are set, who gets access, how data is shared, what happens when a laptop is lost. Auditors read them first. But most organisations' policies are long, copied from templates, contradict each other and are ignored. A clear hierarchy, plain language and a working exception process make the difference between documents that guide behaviour and documents that only exist for audits.

## The hierarchy

| Level | Purpose | Example | Approved by | Changes |
|---|---|---|---|---|
| **Policy** | What and why; principles and responsibilities; short (1–3 pages) | Information Security Policy, Acceptable Use Policy, Access Control Policy | Top management / board | Rarely (yearly review) |
| **Standard** | Mandatory specific requirements implementing a policy | Password and authentication standard (MFA everywhere, passphrases of 12+ characters); encryption standard (TLS 1.2+, AES-256) | CISO | When technology changes |
| **Procedure** | Step-by-step how to | Joiner–mover–leaver procedure; incident reporting procedure | Process owner | As processes change |
| **Guideline** | Recommended practice, not mandatory | Guidance on secure home working | Security team | Freely |

Keep policies stable and short by pushing detail down: "Access to systems is granted on least privilege and reviewed regularly; see the Access Control Standard" in the policy, with "quarterly review of privileged accounts, semi-annual for others" in the standard.

## Writing policies people follow

- **Audience first**: write for the employees and engineers who must act, in plain language; separate the short employee-facing rules (acceptable use) from technical standards.
- **Must / should / may** used consistently (as in RFC 2119), and only for real requirements.
- **Roles, not names**, for responsibilities.
- **Consistent with reality**: if the standard says "quarterly access reviews" and nobody does them, an auditor will find a nonconformity; either do them or change the standard.
- **Enforceable and measurable**: "MFA is required for all remote access" can be checked; "users should be careful" can't.
- **Legal and regulatory alignment**: map each requirement to its sources (ISO controls, 152-FZ, PCI DSS, contracts).
- **Localised** where needed: in Russia, local regulatory documents (such as the personal data processing policy that must be published under 152-FZ, and orders appointing responsible persons) have required content and formats.

A core set for most organisations: information security policy; acceptable use; access control; asset management and data classification; cryptography; secure development; supplier security; incident management; business continuity; backup; privacy/personal data; remote work and mobile devices.

## Exceptions

Real life needs exceptions (a legacy system that can't support MFA, a researcher who needs admin rights). An exception process:

1. Request with business justification, scope and duration.
2. Risk assessment of the exception and **compensating controls** (network isolation, extra monitoring).
3. Approval by someone with authority under the risk appetite (lesson 2.2).
4. Recorded in a register with an **expiry date**; reviewed or renewed, never permanent by default.

Many exceptions for the same rule mean the rule is wrong or the tooling is missing; fix the cause.

## Document control

- Owner, version, approval date, next review date, change history on every document.
- Review at least yearly and after significant changes (new law, incident, reorganisation).
- Publish in one place people actually use (intranet, wiki); retire old versions.
- Track **acknowledgement** of key policies (acceptable use) at onboarding and yearly.

## Common mistakes

- **Copy-paste templates** describing processes that don't exist.
- **40-page policies** mixing principles with configuration details.
- **Policies contradicting each other** (password expiry in one, no expiry in another).
- **Permanent exceptions** without review.
- **Outdated documents** nobody owns.

## Try it

Rewrite this policy statement to be clear and enforceable: "Employees should try to use strong passwords and change them often, and should avoid sharing them unless necessary."

Possible answer: "All accounts used for company systems must be protected by multi-factor authentication where available. Passwords must be at least 12 characters (passphrases are encouraged), unique to each system, and stored only in the company-approved password manager. Passwords must never be shared; shared service accounts are managed through the privileged access management system. Passwords are changed when compromise is suspected, not on a fixed schedule (see the Authentication Standard)."

## Summary

- Use a hierarchy: short stable policies (what and why), mandatory standards (specific requirements), procedures (how), guidelines (advice).
- Write for the audience in plain, measurable language consistent with reality and mapped to requirements.
- Run exceptions with justification, compensating controls, authorised approval and expiry; control documents with owners, versions and reviews.

## Key terms

- **Policy:** A high-level statement of intent and rules approved by leadership.
- **Standard:** Mandatory specific requirements supporting a policy.
- **Procedure:** Step-by-step instructions.
- **Guideline:** Recommended, non-mandatory practice.
- **Exception:** An approved, time-limited deviation from a requirement.
- **Compensating control:** An alternative control reducing risk when a required one can't be used.
