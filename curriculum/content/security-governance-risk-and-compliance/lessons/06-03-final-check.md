---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Design a GRC programme for an organisation
  - Show the course outcomes in a final quiz
skills: [security-risk-management, security-governance-policy, compliance-audit]
sources:
  - title: "NIST Cybersecurity Framework 2.0"
    url: https://www.nist.gov/cyberframework
  - title: "ISO/IEC 27001:2022"
    url: https://www.iso.org/standard/27001
---

## You've reached the end

You can now run security as a managed programme: explain governance, risk and compliance and the roles behind them; choose and map frameworks (ISO 27001, NIST CSF 2.0, CIS Controls, SOC 2); build an ISMS with a scope and Statement of Applicability; assess risks qualitatively and quantitatively, treat them within an approved appetite and track them; manage supplier risk; write policies people follow and handle exceptions; define accountability and build a reporting culture; report meaningful metrics to leadership; meet privacy law (GDPR, 152-FZ) and sector rules (PCI DSS, NIS2, DORA, 187-FZ); test controls and handle audits; plan continuity and recovery; govern incidents and notifications; build security into projects; automate evidence; and plan maturity improvements. The final quiz checks the ideas; the capstone asks you to design a programme for a real organisation.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Foundations | Explain GRC, choose and map frameworks, scope an ISMS and write an SoA |
| 2. Risk management | Assess, treat and register risks within appetite; manage suppliers |
| 3. Governance in practice | Write policies, set roles and culture, report metrics to leaders |
| 4. Compliance | Apply privacy and sector laws, test controls, handle audits |
| 5. Resilience | Run BIAs and DR planning, govern incidents and notifications, secure projects |
| 6. Running the programme | Automate evidence, assess maturity, build roadmaps |

## Design a GRC programme

Before the quiz, sketch a programme for a 1,000-person private clinic network in three Russian cities, with an online booking app and some EU patients:

- **Governance**: board-approved security policy and risk appetite (no appetite for patient safety or health data exposure); CISO reporting to the CEO; DPO/responsible person for personal data; risk owners per clinic; RACI for key processes.
- **Frameworks and obligations**: ISO 27001 ISMS as backbone; 152-FZ with health data as a special category, FSTEC order No. 21 measures at the appropriate protection level, localisation; 187-FZ if the network's systems are categorised as CII in health care; GDPR for EU patients; unified control map.
- **Risk**: scenario-based assessment (ransomware stopping clinical systems, health data leak, booking app compromise, supplier outage) with quantitative estimates for the top risks; register with owners and treatment plans.
- **Suppliers**: tier the hospital information system vendor, cloud provider and lab partners as tier 1 with contracts covering security, notification within hours, localisation and exit.
- **Resilience**: BIA giving RTO under 4 hours for clinical systems with paper fallbacks; immutable backups and restore tests; incident and breach notification matrix (24/72 h to Roskomnadzor, GosSOPKA if CII, GDPR authority if EU data).
- **Assurance and improvement**: internal audit programme, automated evidence for identity, endpoints and backups, quarterly board report with KRIs, three-year roadmap.

## Where to go next

- **Courses here:** Security Operations and Incident Response, Identity and Access Management, Cloud Security, Secure Coding and Application Security, IT Project Management, Communication and Teamwork for Engineers; coming later: Security Architecture.
- **Certifications:** ISO/IEC 27001 Lead Implementer or Lead Auditor, ISACA CISM, CRISC and CISA, (ISC)² CISSP and CGRC, IAPP CIPP/E and CIPM for privacy.
- **Practice:** run a gap assessment of a club, small business or non-profit (with permission) against CIS IG1 and write them a one-year roadmap.

## Key terms

- **ISMS:** Information security management system.
- **Risk appetite:** The risk an organisation is willing to accept.
- **Statement of Applicability:** Annex A controls with justification and status.
- **Control effectiveness:** Whether a control works as intended over time.
- **Business impact analysis:** Assessing the impact of disruption to set recovery objectives.
