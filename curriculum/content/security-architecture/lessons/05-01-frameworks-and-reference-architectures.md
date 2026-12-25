---
title: Frameworks and reference architectures
module: 5
position: 1
minutes: 35
objectives:
  - Use SABSA, NIST CSF and control catalogues in architecture work
  - Build and maintain reference architectures
  - Trace business requirements to controls
skills: [security-architecture-assurance]
sources:
  - title: "NIST Cybersecurity Framework 2.0"
    url: https://www.nist.gov/cyberframework
  - title: "NIST SP 800-53 Rev. 5: Security and privacy controls"
    url: https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final
  - title: "Open Security Architecture: patterns"
    url: https://www.opensecurityarchitecture.org/
---

## Why this matters

Without a structure, security architecture becomes a series of opinions in individual reviews. Frameworks give a shared vocabulary with leaders, auditors and other architects, help you check that nothing important is missing, and let you trace every control back to a business reason. Reference architectures turn those decisions into reusable designs, so a team building its twentieth API doesn't need to rediscover how to do authentication, logging and secrets.

## Frameworks architects use

| Framework | Use in architecture |
|---|---|
| **SABSA** | Business-driven security architecture: starts from business attributes (available, confidential, compliant, auditable) and traces them through conceptual, logical, physical and component layers to controls |
| **NIST CSF 2.0** | Outcomes in six functions (Govern, Identify, Protect, Detect, Respond, Recover); good for roadmaps and talking to leadership |
| **NIST SP 800-53 / ISO 27002 / CIS Controls** | Control catalogues: what controls exist and what good looks like |
| **Russian regulatory requirements** | FSTEC orders (for example No. 17 for state information systems, No. 21 for personal data, No. 239 for critical information infrastructure) and GOST R 57580 for financial organisations define mandatory control sets |
| **TOGAF with security** | Integrate security into enterprise architecture processes |
| **Cloud provider frameworks** | Security pillars of well-architected frameworks, security reference architectures |

## Tracing requirements to controls

SABSA's core idea is traceability: every control should exist because of a business requirement, and every requirement should have controls. A simple matrix shows gaps in both directions:

```python
attributes = {
    "Confidential customer data": ["field encryption", "RBAC with ABAC rules", "DLP on email", "access reviews"],
    "Available order service (99.95%)": ["multi-zone deployment", "DDoS protection", "tested restores"],
    "Auditable payments": ["tamper-evident audit log", "separation of duties"],
    "Compliant with 152-FZ": ["data localisation", "access reviews", "field encryption", "breach notification process"],
    "Recoverable from ransomware": ["immutable backups", "tested restores", "tier-0 isolation"],
}
implemented = {"field encryption", "RBAC with ABAC rules", "multi-zone deployment", "DDoS protection",
               "tamper-evident audit log", "data localisation", "immutable backups", "WAF", "legacy VPN appliance"}

needed = set(c for cs in attributes.values() for c in cs)
for attr, controls in attributes.items():
    missing = [c for c in controls if c not in implemented]
    coverage = 1 - len(missing) / len(controls)
    print(f"{attr:34} {coverage:5.0%} covered" + (f"  missing: {', '.join(missing)}" if missing else ""))
orphans = implemented - needed
print("\ncontrols with no traced requirement:", ", ".join(sorted(orphans)))
```

```text
Confidential customer data           50% covered  missing: DLP on email, access reviews
Available order service (99.95%)     67% covered  missing: tested restores
Auditable payments                   50% covered  missing: separation of duties
Compliant with 152-FZ                50% covered  missing: access reviews, breach notification process
Recoverable from ransomware          33% covered  missing: tested restores, tier-0 isolation

controls with no traced requirement: WAF, legacy VPN appliance
```

No attribute is fully covered, and ransomware recovery is weakest at 33%. Missing controls become roadmap items; access reviews and tested restores each support two attributes, so they're high-value. Orphan controls need either a requirement (the WAF probably supports availability and confidentiality and should be traced) or retirement (a legacy VPN appliance with no requirement is attack surface).

## Reference architectures

A good reference architecture includes: the problem and scope (for example "internet-facing web application handling confidential data"), a diagram, required controls and approved technologies, configuration baselines, threat model, residual risks, and how to deviate. Examples: secure web app, internal API, data platform, remote access, SaaS integration, Kubernetes cluster, landing zone. Back them with **paved roads**: templates, modules, libraries and pipelines that implement the pattern so following it is easier than not.

Maintain them: versioned, owned, reviewed after incidents and technology changes, with measured adoption.

## Common mistakes

- **Framework for its own sake**: mapping without improving anything.
- **Controls without requirements**, which nobody can justify or retire.
- **Reference architectures that are only documents**, not backed by templates.
- **Outdated patterns** still mandated.
- **Ignoring local regulations** in multinational designs.

## Try it

Your company processes personal data in Russia and has a few systems classed as critical information infrastructure (KII). How would frameworks shape your architecture work?

Possible answer: mandatory requirements first: 152-FZ and FSTEC Order No. 21 for personal data systems (protection level determines controls), 187-FZ and FSTEC Order No. 239 for significant KII objects (with categorisation, certified security tools where required, incident reporting to GosSOPKA/NKTsKI); use them as the baseline control sets for those systems' reference architectures; use NIST CSF or ISO 27001 as the overall management and roadmap structure across the company; trace business attributes to controls (SABSA-style) to justify investments beyond compliance; document mapping so one control serves several requirements.

## Summary

- Frameworks (SABSA, NIST CSF 2.0, control catalogues, national regulations, TOGAF, cloud frameworks) provide vocabulary, completeness checks and traceability.
- Trace business attributes and requirements to controls to find gaps and orphan controls.
- Build reference architectures with diagrams, required controls, threat models and paved-road implementations, and keep them maintained.

## Key terms

- **SABSA:** A business-driven security architecture framework.
- **NIST CSF 2.0:** A framework of cybersecurity outcomes in six functions.
- **Control catalogue:** A structured list of security controls.
- **Traceability:** Linking requirements to controls and back.
- **Paved road:** A supported, easy path that implements secure patterns.
