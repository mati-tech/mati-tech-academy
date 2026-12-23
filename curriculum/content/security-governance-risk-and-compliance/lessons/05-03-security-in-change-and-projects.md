---
title: Security in change and projects
module: 5
position: 3
minutes: 30
objectives:
  - Embed security and privacy by design
  - Review architecture and changes for risk
  - Manage technical debt as risk
skills: [security-governance-policy, security-risk-management]
sources:
  - title: "NIST SP 800-160 Vol. 1 Rev. 1: Engineering trustworthy secure systems"
    url: https://csrc.nist.gov/pubs/sp/800/160/v1/r1/final
  - title: "OWASP Threat Modeling"
    url: https://owasp.org/www-community/Threat_Modeling
  - title: "ISO/IEC 27002:2022 control 5.8: Information security in project management"
    url: https://www.iso.org/standard/75652.html
---

## Why this matters

Most new risks arrive through change: a new SaaS tool, a cloud migration, an acquisition, a product feature, a reorganisation. Fixing security after go-live costs far more than designing it in, and often doesn't happen at all. But security reviews that block every project for weeks get bypassed. The goal is a light, early, risk-based process that catches what matters and lets the rest move fast.

## Security and privacy by design

Principles to build in from the start: least privilege, secure defaults, defence in depth, minimise data collected and retained, encrypt sensitive data, log security-relevant events, plan for failure and recovery, and keep it simple. GDPR Article 25 makes **data protection by design and by default** a legal duty; ISO 27001 control A.5.8 requires security in project management.

## A risk-based project gate

At project initiation, a short questionnaire decides how much review is needed:

| Question | Higher-risk answer |
|---|---|
| Does it process personal, payment, health or other regulated data? | Yes, especially at scale or sensitive categories |
| Is it internet-facing or used by customers? | Yes |
| Does it introduce a new supplier or cloud service? | Yes (supplier assessment, lesson 2.3) |
| Does it change authentication, authorisation or network boundaries? | Yes |
| Does it involve AI, profiling or automated decisions about people? | Yes (DPIA, lesson 4.1) |
| Is it business-critical (RTO under a day)? | Yes (continuity, lesson 5.1) |

Low-risk projects follow standard patterns and self-certify; medium-risk get a lightweight review (checklist, approved architecture patterns); high-risk get **threat modelling** (STRIDE, data flow diagrams), a DPIA if needed, a security architecture review, testing (penetration test before launch) and sign-off by risk owners for residual risks.

## Change management

For changes to production systems, include security in the change process: classify changes (standard, normal, emergency), require review for security-relevant ones (firewall rules, access, encryption, logging changes), ensure rollback plans, and record who approved what. Emergency changes get reviewed after the fact. Security tools themselves are changes too: a misconfigured EDR update or firewall rule can cause outages.

## Technical debt is risk

Unsupported operating systems, unpatched legacy applications, hard-coded passwords and missing logging accumulate as **security debt**. Record significant items as risks in the register with owners and plans, prioritise them in roadmaps alongside features, and make end-of-life dates visible (lesson 3.3 of the endpoint course covered OS upgrades). Debt that is consciously accepted is a decision; debt nobody tracks is a surprise waiting to happen.

## Working with agile teams

- Security requirements as **user stories and acceptance criteria** ("as an admin I must use MFA").
- **Security champions** in teams (lesson 3.2).
- **Paved roads**: pre-approved templates, libraries and pipelines with security built in, so the secure way is the easy way.
- **Automated checks** in CI/CD (dependency scanning, static analysis, infrastructure-as-code scanning, secrets detection).
- Review **epics**, not every story.

## Common mistakes

- **Security asked to approve the week before go-live.**
- **Same heavy review for every project.**
- **No owner for residual risks** accepted at launch.
- **Emergency changes never reviewed.**
- **Security debt invisible** to leadership.

## Try it

Marketing wants to launch, in three weeks, a customer loyalty app built by an agency, collecting names, phone numbers, purchase history and location. What security and privacy steps do you require, proportionately?

Possible answer: classify as high risk (customer personal data, location, external developer, internet-facing). Require: supplier assessment of the agency and any hosting provider with a data processing agreement; a DPIA (location tracking and purchase profiling); data minimisation (is precise location needed?), clear consent and privacy notice; data localisation for Russian customers; a quick threat model of the app and back end; secure development requirements in the agency contract (OWASP MASVS for mobile); a penetration test before launch; logging and incident contacts; and a named business owner accepting residual risks. If three weeks isn't enough, launch a reduced version (no location) and add features after review.

## Summary

- Build security and privacy in by design; it's cheaper and, for personal data, a legal duty.
- Use a risk-based project gate: self-certification for low risk, lightweight review for medium, threat modelling, DPIA, testing and sign-off for high.
- Include security in change management, track security debt as risk, and work with agile teams through stories, champions, paved roads and automation.

## Key terms

- **Security by design:** Building security into systems from the start.
- **Privacy by design and by default:** Building data protection in and minimising data by default.
- **Threat modelling:** Systematically identifying threats to a design.
- **Change management:** Controlled process for changes to systems.
- **Security debt:** Accumulated unresolved security weaknesses.
- **Paved road:** A pre-approved, secure default way of building things.
