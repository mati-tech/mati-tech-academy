---
title: Third-party and supply chain risk
module: 2
position: 3
minutes: 35
objectives:
  - Assess vendors proportionately
  - Use contracts and security clauses
  - Monitor suppliers over time
skills: [security-risk-management, compliance-audit]
sources:
  - title: "NIST SP 800-161 Rev. 1: Cybersecurity supply chain risk management practices"
    url: https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final
  - title: "ENISA: Threat landscape for supply chain attacks"
    url: https://www.enisa.europa.eu/publications/threat-landscape-for-supply-chain-attacks
  - title: "Wikipedia: 2020 United States federal government data breach (SolarWinds)"
    url: https://en.wikipedia.org/wiki/2020_United_States_federal_government_data_breach
---

## Why this matters

Modern organisations run on suppliers: cloud platforms, SaaS tools, payroll providers, IT outsourcers, software libraries. Each one can leak your data, go down, or be the attacker's route in. SolarWinds (2020) shipped a backdoored update to about 18,000 customers; the MOVEit file-transfer vulnerability (2023) exposed data at thousands of organisations through their suppliers; the 2024 CrowdStrike update crash grounded flights and stopped hospitals. You can outsource the work, but not the accountability.

## Tiering suppliers

You can't deeply assess hundreds of suppliers, so tier them by **inherent risk**: what data they handle, how critical the service is, and what access they have:

```python
suppliers = [
    {"name": "Cloud hosting provider", "data": "all customer data", "access": "infrastructure", "critical": True, "personal_data": True},
    {"name": "Payroll SaaS", "data": "employee personal data", "access": "none", "critical": False, "personal_data": True},
    {"name": "IT outsourcer (remote admin)", "data": "any", "access": "privileged remote", "critical": True, "personal_data": True},
    {"name": "Marketing email platform", "data": "customer emails", "access": "none", "critical": False, "personal_data": True},
    {"name": "Office cleaning company", "data": "none", "access": "physical, office hours", "critical": False, "personal_data": False},
    {"name": "Open-source logging library", "data": "processes logs in our app", "access": "runs in production", "critical": True, "personal_data": False},
]

def tier(s):
    points = 3 * s["critical"] + 2 * s["personal_data"] + {"none": 0, "physical, office hours": 1, "runs in production": 2, "infrastructure": 3, "privileged remote": 3}[s["access"]]
    return ("1 (high)" if points >= 6 else "2 (medium)" if points >= 2 else "3 (low)"), points

due_diligence = {"1 (high)": "questionnaire + evidence (ISO 27001 certificate / SOC 2 Type II report), contract security schedule, right to audit, annual review",
                 "2 (medium)": "short questionnaire + certificate or report if available, standard clauses, review every 2 years",
                 "3 (low)": "basic clauses (confidentiality), no assessment"}
for s in sorted(suppliers, key=lambda s: -tier(s)[1]):
    t, pts = tier(s)
    print(f"tier {t:10} ({pts} pts) {s['name']}")
print()
for t, dd in due_diligence.items():
    print(f"tier {t}: {dd}")
```

```text
tier 1 (high)   (8 pts) Cloud hosting provider
tier 1 (high)   (8 pts) IT outsourcer (remote admin)
tier 2 (medium) (5 pts) Open-source logging library
tier 2 (medium) (2 pts) Payroll SaaS
tier 2 (medium) (2 pts) Marketing email platform
tier 3 (low)    (1 pts) Office cleaning company

tier 1 (high): questionnaire + evidence (ISO 27001 certificate / SOC 2 Type II report), contract security schedule, right to audit, annual review
tier 2 (medium): short questionnaire + certificate or report if available, standard clauses, review every 2 years
tier 3 (low): basic clauses (confidentiality), no assessment
```

Open-source components count as suppliers too: manage them with an SBOM (software bill of materials), dependency scanning and update policies (the Log4Shell vulnerability in 2021 showed how deep they go).

## Assessing and contracting

- **Due diligence**: questionnaires (standardised ones like SIG or CAIQ save effort), certificates (ISO 27001 with a scope that actually covers the service), **SOC 2 Type II** reports (read the exceptions and the complementary user entity controls you must operate), penetration test summaries, financial stability.
- **Contract clauses**: security requirements, breach notification within hours (so you can meet your own deadlines, lesson 5.2), sub-processor approval, data location (152-FZ localisation, GDPR transfer rules), right to audit, return and deletion of data at termination, liability and insurance, service levels.
- **Data processing agreements** wherever the supplier processes personal data on your behalf (GDPR Article 28; under 152-FZ a "processing instruction" with required content).
- **Shared responsibility**: in cloud services, know what the provider secures and what remains yours (configuration, identities, data).

## Monitoring over time

Risk changes after signing: re-assess high-tier suppliers annually, monitor security ratings and news of breaches, track their certificate expiry and SOC 2 report periods, include key suppliers in incident and continuity exercises, and plan **exit strategies** for critical ones (data export, alternative provider), which regulations like DORA now require for financial entities.

## Common mistakes

- **Same heavy questionnaire for every supplier**, so nobody completes them properly.
- **Accepting a certificate** without checking its scope.
- **No breach notification clause**, leaving you unaware for weeks.
- **Forgetting open-source and fourth parties** (your suppliers' suppliers).
- **No offboarding**, leaving former suppliers with access and data.

## Try it

Your company wants to adopt a new AI transcription SaaS for customer calls. What would you check before signing?

Possible answer: tier it high (customer personal data, possibly sensitive content). Check where data is stored and processed (localisation and transfer rules), whether customer data is used to train models (opt out contractually), retention and deletion, sub-processors (which AI model providers), security evidence (ISO 27001 scope, SOC 2 Type II, pentest), access controls and SSO/MFA support, encryption, breach notification timelines and liability; sign a data processing agreement; update privacy notices and possibly run a DPIA (lesson 4.1); plan an exit (export and deletion).

## Summary

- Suppliers, including open-source components, are part of your attack surface; accountability stays with you.
- Tier suppliers by data, criticality and access, and scale due diligence accordingly; read certificate scopes and SOC 2 exceptions.
- Use contracts (security schedule, breach notification, data location, audit rights, deletion), monitor over time and plan exits.

## Key terms

- **Third-party risk:** Risk arising from suppliers and partners.
- **Fourth party:** A supplier's own supplier.
- **SBOM:** Software bill of materials listing components.
- **SOC 2 Type II:** A report on controls' operating effectiveness over a period.
- **Data processing agreement:** A contract governing a processor's handling of personal data.
- **Exit strategy:** A plan to leave a supplier without disruption.
