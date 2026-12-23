---
title: What GRC is and why it matters
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Explain governance, risk management and compliance
  - Describe how GRC supports business goals
  - Identify GRC roles in an organisation
skills: [security-governance-policy]
sources:
  - title: "NIST Cybersecurity Framework 2.0 (Govern function)"
    url: https://www.nist.gov/cyberframework
  - title: "ISACA: COBIT framework overview"
    url: https://www.isaca.org/resources/cobit
  - title: "OCEG: what GRC is"
    url: https://www.oceg.org/
---

## Why this matters

Firewalls, EDR and patching protect systems, but someone has to decide **which** risks matter most, **how much** to spend, **who** is responsible, and how to **prove** to customers, auditors and regulators that the organisation is in control. Breaches at well-funded companies are often failures of governance rather than technology: a known risk nobody owned, a vendor nobody assessed, a policy nobody followed. **GRC** is the discipline that turns security from a collection of tools into a managed programme aligned with the business.

## The three parts

- **Governance**: how decisions about security are made and who is accountable. Leadership sets direction (strategy, risk appetite, policies), assigns roles and funds the programme, and checks that it works.
- **Risk management**: identifying what could go wrong, how likely and how bad it would be, and deciding what to do about it (mitigate, transfer, avoid, accept).
- **Compliance**: meeting obligations from laws (GDPR, Russia's 152-FZ on personal data, 187-FZ on critical information infrastructure), industry standards (PCI DSS for card payments), contracts and customer requirements (SOC 2 reports, ISO 27001 certificates), and the organisation's own policies, and being able to show it.

They depend on each other: governance decides the risk appetite, risk management prioritises controls within it, compliance requirements add mandatory controls, and evidence from compliance feeds back into governance decisions.

## GRC and the business

Good GRC **enables** the business rather than just saying no:

- Winning customers: enterprise buyers ask for ISO 27001 certificates or SOC 2 reports and send security questionnaires.
- Entering markets: payment processing needs PCI DSS; EU operations need GDPR and possibly NIS2 or DORA compliance.
- Spending wisely: risk analysis shows where a rouble or euro of security spending reduces the most risk.
- Insurance: cyber insurers price premiums by security maturity.
- Avoiding penalties: GDPR fines reach 4% of global turnover; Russia introduced turnover-based fines for repeated personal data leaks in 2025.

The aim isn't zero risk (impossible and unaffordable) but **risk the organisation has chosen to accept**, with evidence.

## Who does what

| Role | Responsibility |
|---|---|
| Board / top management | Sets risk appetite, approves policy and budget, oversees the programme (accountability can't be delegated) |
| CISO / head of security | Leads the programme, advises leadership, reports risk |
| Risk owners (business managers) | Own specific risks and decide treatment within appetite |
| Control owners | Operate and maintain controls (for example the IT manager for backups) |
| GRC / compliance team | Frameworks, risk processes, policies, audits, evidence |
| Data protection officer (DPO) | Privacy compliance (required by GDPR in some cases; a person responsible for personal data processing under 152-FZ) |
| Internal audit | Independent assurance that controls work |
| Everyone | Following policies, reporting incidents |

The **three lines model** describes this: the first line (operations) owns and manages risk, the second line (risk and compliance functions) sets frameworks and monitors, and the third line (internal audit) provides independent assurance.

## Common mistakes

- **Compliance as a checkbox**: passing an audit without reducing real risk.
- **Security owning business risks** instead of business owners.
- **Policies written for auditors**, not for the people who must follow them.
- **No risk appetite**, so every decision becomes an argument.
- **GRC isolated from engineering**, producing paperwork that doesn't match reality.

## Try it

A 200-person software company has good engineers and tools, but just lost a large deal because it couldn't answer a customer's security questionnaire or show a certification. What GRC steps would you propose first?

Possible answer: get leadership sponsorship and name an accountable owner for security; define the scope (the product and the systems supporting it); pick a framework customers recognise (ISO 27001 or SOC 2, depending on the market); do a first risk assessment and gap analysis; write the core policies (information security, access control, incident response, supplier management) to match how the company actually works; start collecting evidence of existing controls; create a standard answer library for questionnaires; and set a roadmap to certification or a SOC 2 report within 9–12 months.

## Summary

- Governance sets direction and accountability, risk management decides what to do about what could go wrong, and compliance meets and proves obligations.
- GRC supports the business: winning customers, entering markets, spending wisely and avoiding penalties.
- Clear roles (board, CISO, risk and control owners, GRC team, DPO, internal audit) and the three lines model keep it working.

## Key terms

- **Governance:** The system by which decisions and accountability for security are set.
- **Risk appetite:** The amount and type of risk an organisation is willing to accept.
- **Compliance:** Meeting legal, regulatory, contractual and policy obligations.
- **Risk owner:** The person accountable for a specific risk.
- **Control owner:** The person responsible for operating a control.
- **Three lines model:** Operations, oversight functions and independent audit.
