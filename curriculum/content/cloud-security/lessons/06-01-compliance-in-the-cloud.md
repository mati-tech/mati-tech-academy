---
title: Compliance in the cloud
module: 6
position: 1
minutes: 30
objectives:
  - Explain how common standards and laws apply to cloud workloads
  - Use provider compliance reports and the shared responsibility model for audits
  - Automate evidence collection and continuous compliance
skills: [cloud-security-posture]
sources:
  - title: "AWS Artifact"
    url: https://aws.amazon.com/artifact/
  - title: "Microsoft Service Trust Portal"
    url: https://servicetrust.microsoft.com/
  - title: "ISO/IEC 27001 overview"
    url: https://www.iso.org/standard/27001
  - title: "PCI Security Standards Council"
    url: https://www.pcisecuritystandards.org/
---

## Why this matters

Banks, hospitals, government agencies and companies selling to them must prove that their systems meet standards and laws. Cloud providers carry many certifications, but those cover **their** part of the shared responsibility model. Auditors will ask how **you** configured and operated your workloads, and the answer must come with evidence.

## Common frameworks

| Framework | What it is | Typical use |
| --- | --- | --- |
| **ISO/IEC 27001** (+ 27017 cloud, 27018 personal data in cloud) | Certifiable information security management system | International organisations, tenders |
| **SOC 2** (Type I/II) | US attestation report on security controls over time | SaaS providers selling to businesses |
| **PCI DSS v4.0** | Rules for handling payment card data | Anyone storing, processing or transmitting card data |
| **GDPR** and national privacy laws (e.g. Russia's 152-FZ) | Legal requirements for personal data | Anyone processing personal data of covered people |
| **HIPAA** (US), national health data rules | Health data protection | Healthcare |
| **NIST CSF / SP 800-53**, **CIS Controls** | Control frameworks | Government, general baselines |
| Sector and national rules (central bank regulations, government cloud requirements) | Local obligations | Finance, public sector |

Many controls overlap; map them once (for example with the CSA Cloud Controls Matrix) and reuse evidence.

## Inheriting from the provider

Providers publish audit reports and certifications (**AWS Artifact**, **Microsoft Service Trust Portal**, **Google Cloud Compliance Reports Manager**): physical security, hardware, hypervisor, their staff controls. Your auditor relies on these for the provider's layers. You also inherit **eligibility**: only services listed as in scope for a standard (for example PCI DSS or HIPAA-eligible services) should process that data.

## Your responsibilities, in cloud terms

| Control area | Cloud implementation |
| --- | --- |
| Access control | Federated identity, MFA, least privilege, access reviews, JIT admin |
| Logging and monitoring | Organisation trails, central immutable archive, threat detection, alert handling |
| Encryption | KMS/CMK policies, TLS enforcement, key rotation |
| Change management | IaC, pull requests, CI/CD approvals, audit of pipeline changes |
| Vulnerability management | Scanning, patch SLAs, posture management |
| Backup and continuity | Immutable backups, tested restores, DR plans |
| Data protection and residency | Region guardrails, classification, retention, deletion |
| Incident response | Playbooks, exercises, notification procedures |

For **PCI DSS**, **reduce scope**: isolate card data in a separate account and network segment, use tokenisation or a payment provider's hosted fields so card numbers never touch most of your systems.

## Continuous compliance

Instead of screenshots once a year:

- **Policy as code** and guardrails enforce controls continuously.
- **Conformance packs and standards** in AWS Config / Security Hub, Azure Policy regulatory compliance dashboards, Security Command Center compliance reports map findings to frameworks (CIS, PCI DSS, NIST, ISO).
- **Audit Manager** (AWS), Microsoft Purview Compliance Manager, or GRC tools collect evidence automatically.
- **IaC repositories and pipeline logs** are strong evidence for change management.
- Assign **control owners** and review regularly.

## Common mistakes

- **"The cloud provider is certified, so we are."**
- **Using services not in scope** for a regulated workload.
- **Manual evidence gathering** every audit season.
- **Large compliance scope** because regulated data is everywhere.

## Try it

1. A start-up wants to accept card payments in its app. How can it minimise PCI DSS scope?
2. An auditor asks for evidence that only approved changes reach production. What can you show?

Possible answers: 1. Use a payment provider's hosted payment page or SDK fields so card data goes directly to the provider and never touches the start-up's servers (the simplest self-assessment level); store only tokens and last four digits; keep anything that remains in a segmented account. 2. Branch protection and required reviews on the IaC and application repositories, pipeline logs showing tests, approvals and environment protections for production, CloudTrail evidence that production changes come only from the pipeline role, guardrails or detection for console changes, and change tickets linked to pull requests.

## Summary

- Frameworks and laws (ISO 27001, SOC 2, PCI DSS, privacy laws, sector rules) apply to your part of the shared model.
- Use provider reports for their layers; use only in-scope services for regulated data.
- Implement controls with cloud-native mechanisms and reduce scope through isolation and tokenisation.
- Achieve continuous compliance with guardrails, compliance dashboards and automated evidence.

## Key terms

- **Compliance framework:** A defined set of requirements or controls.
- **Attestation report:** An auditor's report on controls, such as SOC 2.
- **Scope reduction:** Limiting which systems handle regulated data.
- **Continuous compliance:** Ongoing automated checking of controls.
- **GRC:** Governance, risk and compliance.
