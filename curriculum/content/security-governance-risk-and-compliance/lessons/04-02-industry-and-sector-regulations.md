---
title: Industry and sector regulations
module: 4
position: 2
minutes: 35
objectives:
  - Explain PCI DSS v4.0, SOC 2, NIS2 and DORA
  - Recognise critical infrastructure rules such as 187-FZ
  - Plan for overlapping requirements
skills: [compliance-audit]
sources:
  - title: "PCI Security Standards Council: PCI DSS v4.0.1"
    url: https://www.pcisecuritystandards.org/document_library/
  - title: "Directive (EU) 2022/2555 (NIS2), official text"
    url: https://eur-lex.europa.eu/eli/dir/2022/2555/oj
  - title: "Regulation (EU) 2022/2554 (DORA), official text"
    url: https://eur-lex.europa.eu/eli/reg/2022/2554/oj
  - title: "Federal Law No. 187-FZ 'On the security of critical information infrastructure' (ConsultantPlus)"
    url: https://www.consultant.ru/document/cons_doc_LAW_220885/
---

## Why this matters

Beyond general privacy law, many organisations face sector rules: anyone accepting card payments must comply with PCI DSS; SaaS vendors selling to enterprises are asked for SOC 2 reports; EU essential and important entities fall under NIS2; EU financial firms under DORA; and in Russia, owners of critical information infrastructure under 187-FZ. These regimes have different scopes, audiences and deadlines, but they overlap heavily, and knowing them lets you design one programme that satisfies several.

## The main regimes

| Regime | Who | What it requires | How compliance is shown |
|---|---|---|---|
| **PCI DSS v4.0.1** (card industry standard) | Anyone storing, processing or transmitting cardholder data, and service providers affecting its security | 12 requirements (network security, secure configuration, protecting stored data, encryption in transit, malware protection, secure development, access control, MFA, physical security, logging, testing, policy); future-dated v4.0 requirements mandatory since 31 March 2025 | Self-assessment questionnaire (SAQ) or Report on Compliance by a QSA, depending on volume; quarterly ASV scans |
| **SOC 2** (AICPA attestation) | Service organisations, mainly SaaS, for their customers | Controls meeting Trust Services Criteria: security (required), availability, confidentiality, processing integrity, privacy | Type I (design at a date) or Type II (operation over 3–12 months) report by a CPA firm |
| **NIS2** (EU directive, transposed by 17 Oct 2024) | Medium and large "essential" and "important" entities in 18 sectors (energy, transport, health, digital infrastructure, ICT service management, manufacturing, public administration…) | Risk management measures (Art. 21), supply chain security, incident reporting (24 h early warning, 72 h notification, 1-month final report), **management body accountability** and training | Supervision by national authorities; fines up to €10M or 2% of turnover for essential entities |
| **DORA** (EU regulation, applies from 17 Jan 2025) | Financial entities (banks, insurers, investment firms, payment institutions, crypto-asset providers) and critical ICT third-party providers | ICT risk management, incident classification and reporting, digital operational resilience testing (threat-led penetration testing for significant firms), ICT third-party risk (register of contracts, exit plans), information sharing | Supervision by financial regulators |
| **187-FZ** (Russia) | Subjects of critical information infrastructure (CII) in sectors such as health, science, transport, communications, energy, banking, fuel, nuclear, defence, mining, metallurgy, chemicals | Categorise CII objects (significance categories 1–3), build security systems per FSTEC requirements (order No. 239 for significant objects), connect to **GosSOPKA** and report incidents to NKTsKI, use trusted software and hardware (with an ongoing transition to domestic solutions) | FSTEC oversight; criminal liability (Criminal Code art. 274.1) for unlawful impact on CII |

Others you may meet: HIPAA (US health data), the Bank of Russia's regulations and GOST R 57580 for financial organisations, the EU **Cyber Resilience Act** for products with digital elements, the EU AI Act, and sector-specific national rules.

## Scoping is the biggest lever

Most of the cost of PCI DSS depends on how much of your environment touches card data. **Reduce scope**: use a payment provider's hosted payment page or iframe so card numbers never reach your servers, tokenise stored references, segment networks so the cardholder data environment is small and isolated. The same thinking applies elsewhere: the fewer systems hold sensitive data, the less there is to protect and audit.

## Handling overlaps

The requirements overlap far more than they differ: almost all demand risk assessment, access control with MFA, logging and monitoring, vulnerability management, incident response with notification, supplier management, business continuity and governance. Use a **unified control framework** (lesson 1.2): implement each control once, map it to every regime, collect evidence once, and track regime-specific extras separately (PCI's quarterly ASV scans, DORA's register of ICT contracts, 187-FZ's categorisation and FSTEC-certified tools).

## Common mistakes

- **Not realising a regime applies** (an EU subsidiary of a Russian company falling under NIS2; a payment page that pulls card data through your server).
- **PCI scope creep** through flat networks.
- **SOC 2 Type I treated as proof of operation.**
- **Separate projects for every regime.**
- **Ignoring management accountability provisions** (NIS2 requires management bodies to approve measures and receive training).

## Try it

An online retailer stores card numbers in its order database "for faster repeat purchases" and runs its shop on a flat network. What would you recommend for PCI DSS?

Possible answer: stop storing card numbers (avoidance): switch to the payment provider's tokenisation for repeat purchases and a hosted payment page so card data never touches the retailer's servers; securely delete existing stored card data (and check backups and logs); this could move the retailer from a full assessment to a much simpler SAQ (such as SAQ A) if no card data passes through its systems; segment whatever remains in scope; then complete the appropriate SAQ and quarterly ASV scans.

## Summary

- PCI DSS protects card data with 12 requirements; SOC 2 attests service organisations' controls; NIS2 and DORA impose EU risk management, reporting and management accountability; 187-FZ governs Russian critical information infrastructure with FSTEC requirements and GosSOPKA.
- Reduce scope (hosted payment pages, tokenisation, segmentation) to cut cost and risk.
- Map overlapping requirements to a unified control set and track regime-specific extras.

## Key terms

- **Cardholder data environment (CDE):** Systems that store, process or transmit card data.
- **QSA / ASV:** Qualified Security Assessor / Approved Scanning Vendor (PCI).
- **SAQ:** PCI self-assessment questionnaire.
- **Essential / important entity:** NIS2 categories of regulated organisations.
- **CII:** Critical information infrastructure (187-FZ).
- **GosSOPKA:** Russia's state system for detecting, preventing and responding to computer attacks.
