---
title: Building an information security management system
module: 1
position: 3
minutes: 35
objectives:
  - Define ISMS scope and context
  - Run the plan-do-check-act cycle
  - Produce a statement of applicability
skills: [security-governance-policy, compliance-audit]
sources:
  - title: "ISO/IEC 27001:2022 Information security management systems: requirements"
    url: https://www.iso.org/standard/27001
  - title: "ISO/IEC 27002:2022 Information security controls"
    url: https://www.iso.org/standard/75652.html
  - title: "Wikipedia: ISO/IEC 27001"
    url: https://en.wikipedia.org/wiki/ISO/IEC_27001
---

## Why this matters

An **ISMS** is the management machinery that keeps security working year after year: who decides, how risks are found and treated, how controls are checked, and how the whole thing improves. Without it, security depends on a few motivated people and decays when they leave or get busy. ISO 27001 is the most widely used model, and its clauses are a good blueprint even if you never seek certification.

## The ISO 27001 clauses

| Clause | Requirement | In practice |
|---|---|---|
| 4 Context | Understand internal/external issues, interested parties and their requirements; define **scope** | List of laws, contracts, customers' needs; scope statement |
| 5 Leadership | Top management commitment, **information security policy**, roles and responsibilities | Signed policy, named owners |
| 6 Planning | **Risk assessment and treatment** processes, **Statement of Applicability**, security objectives | Risk method, risk register, SoA, measurable objectives |
| 7 Support | Resources, competence, awareness, communication, documented information | Training records, document control |
| 8 Operation | Run the risk processes and controls; manage changes and outsourced processes | Risk treatment plan carried out |
| 9 Performance evaluation | Monitoring and measurement, **internal audit**, **management review** | Metrics, audit programme, review minutes |
| 10 Improvement | Nonconformities, **corrective action**, continual improvement | Corrective action log |

This follows the **plan–do–check–act** (PDCA) cycle: plan (context, risk, objectives), do (implement controls), check (measure, audit, review), act (correct and improve).

## Scope

Scope says which organisation units, locations, systems, processes and data the ISMS covers. A good scope is **meaningful to customers** (for example "the development, operation and support of the CloudBooks SaaS platform, including its AWS and Yandex Cloud environments, offices in Moscow and Kazan") and has clear interfaces (what's outside and how it's controlled, such as a parent company's HR system). Too narrow a scope ("the server room") looks like an attempt to get an easy certificate; too wide may be impossible to deliver in the first cycle.

## Statement of Applicability

The **SoA** lists every Annex A control, whether it applies, why (risk, legal, contractual or business reasons), and its implementation status. Excluding a control needs a justification. A slice of one:

```python
soa = [
    ("A.5.1", "Policies for information security", True, "contract, risk R-01", "implemented"),
    ("A.5.23", "Information security for use of cloud services", True, "risk R-07 (all production in cloud)", "partial"),
    ("A.7.4", "Physical security monitoring", True, "risk R-12 (office with laptops)", "implemented"),
    ("A.7.13", "Equipment maintenance", False, "no owned data centre equipment; cloud provider responsibility, covered by A.5.23", "n/a"),
    ("A.8.5", "Secure authentication", True, "risks R-03, R-04; customer contracts", "implemented"),
    ("A.8.11", "Data masking", True, "152-FZ personal data in test environments, risk R-09", "planned"),
    ("A.8.28", "Secure coding", True, "risk R-05 (we develop the product)", "partial"),
]
applicable = [r for r in soa if r[2]]
print(f"{'control':7} {'applies':7} {'status':11} justification")
for cid, name, applies, why, status in soa:
    print(f"{cid:7} {('yes' if applies else 'no'):7} {status:11} {why}")
by_status = {s: sum(1 for r in applicable if r[4] == s) for s in ["implemented", "partial", "planned"]}
print("\napplicable controls by status:", by_status)
missing_reason = [r[0] for r in soa if not r[3]]
print("controls without justification (audit finding!):", missing_reason or "none")
```

```text
control applies status      justification
A.5.1   yes     implemented contract, risk R-01
A.5.23  yes     partial     risk R-07 (all production in cloud)
A.7.4   yes     implemented risk R-12 (office with laptops)
A.7.13  no      n/a         no owned data centre equipment; cloud provider responsibility, covered by A.5.23
A.8.5   yes     implemented risks R-03, R-04; customer contracts
A.8.11  yes     planned     152-FZ personal data in test environments, risk R-09
A.8.28  yes     partial     risk R-05 (we develop the product)

applicable controls by status: {'implemented': 3, 'partial': 2, 'planned': 1}
controls without justification (audit finding!): none
```

Auditors check that every exclusion is justified, every included control traces to risks or requirements, and the status matches evidence.

## Getting to certification

A typical path for a mid-sized company takes 6–12 months: gap analysis → scope and policy → risk assessment and SoA → implement and operate controls (with records for at least a few months) → internal audit → management review → **certification audit** by an accredited body in two stages (stage 1: documentation readiness; stage 2: effectiveness) → annual **surveillance audits** → **recertification** every three years. Organisations certified to ISO 27001:2013 had to transition to the 2022 version by 31 October 2025.

## Keeping it alive

- Management review at least yearly, with real decisions recorded.
- Risk assessment repeated at planned intervals and after significant changes.
- An internal audit programme covering the whole scope over the cycle.
- Corrective actions tracked to closure, with root cause analysis.
- Metrics (lesson 3.3) showing whether objectives are met.

## Common mistakes

- **Buying a template pack** and producing documents unrelated to reality.
- **A scope that excludes the systems customers care about.**
- **An SoA with exclusions but no justification.**
- **Internal audits done by the people who run the controls** (lack of independence).
- **Management reviews that are just slide shows** with no decisions.

## Try it

Write a scope statement for an ISMS at a company that develops and runs an online booking platform for clinics, with developers in Novosibirsk, support staff in Yekaterinburg, and hosting with a Russian cloud provider.

Possible answer: "The ISMS covers the development, hosting, operation and customer support of the ClinicBook online booking platform, including its production and staging environments hosted on [provider] in the Moscow region, the software development activities in the Novosibirsk office, the customer support operations in the Yekaterinburg office, and remote staff accessing these systems. It includes the processing of patients' and clinics' personal data on the platform. Corporate finance and HR systems are outside the scope; interfaces with them are managed through documented controls (A.5.19–A.5.23 for suppliers, HR onboarding and offboarding procedures)."

## Summary

- An ISMS (ISO 27001 clauses 4–10) runs security as a management system through plan–do–check–act.
- Define a meaningful scope, run risk assessment and treatment, and produce a justified Statement of Applicability.
- Certification involves stage 1 and 2 audits, annual surveillance and triennial recertification; keep the ISMS alive with reviews, audits and corrective actions.

## Key terms

- **ISMS scope:** The boundaries of the management system.
- **Statement of Applicability (SoA):** The list of Annex A controls with applicability, justification and status.
- **PDCA:** Plan–do–check–act improvement cycle.
- **Internal audit:** The organisation's own independent check of the ISMS.
- **Management review:** Top management's periodic review and decisions on the ISMS.
- **Nonconformity:** Failure to meet a requirement.
