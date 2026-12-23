---
title: Frameworks and standards
module: 1
position: 2
minutes: 35
objectives:
  - Compare ISO 27001, NIST CSF 2.0 and CIS Controls
  - Map controls between frameworks
  - Choose frameworks for an organisation
skills: [security-governance-policy, compliance-audit]
sources:
  - title: "NIST Cybersecurity Framework 2.0 (NIST CSWP 29, 2024)"
    url: https://www.nist.gov/cyberframework
  - title: "ISO/IEC 27001:2022"
    url: https://www.iso.org/standard/27001
  - title: "CIS Critical Security Controls v8.1"
    url: https://www.cisecurity.org/controls
---

## Why this matters

Nobody should invent a security programme from scratch. **Frameworks** collect decades of experience into structured lists of what to do, and customers, auditors and regulators expect you to use recognised ones. But there are dozens, they overlap heavily, and choosing badly means duplicated work or a programme nobody outside understands. Knowing the main ones and how they relate lets you build once and satisfy many.

## The main frameworks

| Framework | What it is | Structure | Typical use |
|---|---|---|---|
| **ISO/IEC 27001:2022** | International standard for an information security management system (ISMS); certifiable | Clauses 4–10 (management system requirements) + Annex A: 93 controls in 4 themes (organisational 37, people 8, physical 14, technological 34) | Certification for customers worldwide; ISO 27002 gives guidance on each control |
| **NIST CSF 2.0** (2024) | Voluntary framework of outcomes | 6 functions: **Govern**, Identify, Protect, Detect, Respond, Recover; 22 categories, 106 subcategories; profiles and tiers | Describing and improving a programme; common in the US and globally |
| **CIS Controls v8.1** | Prioritised technical safeguards | 18 controls, 153 safeguards in Implementation Groups IG1–IG3 | Practical starting point; IG1 is "essential cyber hygiene" for small organisations |
| **NIST SP 800-53 Rev. 5** | Detailed control catalogue | 20 families, 1,000+ controls and enhancements | US federal systems; deep reference |
| **SOC 2** (AICPA) | Attestation report on controls against Trust Services Criteria | Security plus optional availability, confidentiality, processing integrity, privacy | SaaS vendors proving controls to customers |
| **COBIT 2019** | IT governance framework | Governance and management objectives | Aligning IT with business governance |

Sector and national requirements add their own: **PCI DSS** for card data, **HIPAA** for US health data, **NIS2** and **DORA** in the EU (lesson 4.2), and in Russia the FSTEC requirements (for example orders No. 17 for state information systems, No. 21 for personal data systems, No. 239 for significant critical infrastructure objects) and GOST R 57580 for financial organisations.

## How they relate

ISO 27001 tells you **how to run** a management system (scope, risk assessment, objectives, internal audit, management review, improvement) and offers controls; NIST CSF tells you **what outcomes** to achieve; CIS tells you **which technical steps first**; SOC 2 and certifications let you **prove** it to others. Many organisations run an ISO 27001 ISMS, describe their posture with CSF, start technical work with CIS IG1, and map everything to customer and regulatory demands.

## Mapping controls

One control often satisfies several frameworks. A **control map** (unified control framework) lets you implement and test each control once:

```python
controls = {
    "MFA for remote and admin access": {"ISO 27001": ["A.8.5"], "NIST CSF 2.0": ["PR.AA-03"], "CIS v8.1": ["6.3", "6.5"], "PCI DSS 4.0": ["8.4.2", "8.4.3"]},
    "Asset inventory": {"ISO 27001": ["A.5.9"], "NIST CSF 2.0": ["ID.AM-01", "ID.AM-02"], "CIS v8.1": ["1.1", "2.1"], "PCI DSS 4.0": ["12.5.1"]},
    "Security awareness training": {"ISO 27001": ["A.6.3"], "NIST CSF 2.0": ["PR.AT-01"], "CIS v8.1": ["14.1"], "PCI DSS 4.0": ["12.6.1"]},
    "Backups tested": {"ISO 27001": ["A.8.13"], "NIST CSF 2.0": ["PR.DS-11"], "CIS v8.1": ["11.2", "11.5"]},
    "Supplier security assessment": {"ISO 27001": ["A.5.19", "A.5.21"], "NIST CSF 2.0": ["GV.SC-06", "GV.SC-07"], "CIS v8.1": ["15.4"], "PCI DSS 4.0": ["12.8.3"]},
}
status = {"MFA for remote and admin access": "implemented", "Asset inventory": "partial", "Security awareness training": "implemented",
          "Backups tested": "missing", "Supplier security assessment": "partial"}

for fw in ["ISO 27001", "NIST CSF 2.0", "CIS v8.1", "PCI DSS 4.0"]:
    relevant = [c for c, m in controls.items() if fw in m]
    done = [c for c in relevant if status[c] == "implemented"]
    refs = sum(len(controls[c][fw]) for c in relevant)
    print(f"{fw:13} {len(done)}/{len(relevant)} mapped controls implemented, covering {refs} framework references")
print("\nwork queue (each fixes requirements in several frameworks at once):")
for c, s in status.items():
    if s != "implemented":
        print(f"  {c:30} [{s:7}] -> " + ", ".join(f"{fw} {'/'.join(r)}" for fw, r in controls[c].items()))
```

```text
ISO 27001     2/5 mapped controls implemented, covering 6 framework references
NIST CSF 2.0  2/5 mapped controls implemented, covering 7 framework references
CIS v8.1      2/5 mapped controls implemented, covering 8 framework references
PCI DSS 4.0   2/4 mapped controls implemented, covering 5 framework references

work queue (each fixes requirements in several frameworks at once):
  Asset inventory                [partial] -> ISO 27001 A.5.9, NIST CSF 2.0 ID.AM-01/ID.AM-02, CIS v8.1 1.1/2.1, PCI DSS 4.0 12.5.1
  Backups tested                 [missing] -> ISO 27001 A.8.13, NIST CSF 2.0 PR.DS-11, CIS v8.1 11.2/11.5
  Supplier security assessment   [partial] -> ISO 27001 A.5.19/A.5.21, NIST CSF 2.0 GV.SC-06/GV.SC-07, CIS v8.1 15.4, PCI DSS 4.0 12.8.3
```

The control references above are indicative for teaching; real mappings come from official crosswalks (NIST's OLIR mappings, CIS mapping documents, the Secure Controls Framework) and should be checked against current versions.

## Choosing frameworks

Ask: what do customers and regulators require? What does the market recognise (ISO 27001 internationally and in Russia, SOC 2 in North America)? How mature and large are we (CIS IG1 for a small firm, full ISMS later)? What sector rules apply? Then pick **one primary management framework**, map others onto it, and avoid running parallel programmes.

## Common mistakes

- **Collecting frameworks** and running each as a separate project.
- **Treating Annex A as a checklist** without the ISO 27001 risk process behind it.
- **Using outdated versions** (ISO 27001:2013, CSF 1.1) after transition deadlines.
- **Copying another company's controls** without fitting them to your risks.
- **Ignoring national requirements** that apply in the countries where you operate.

## Try it

A Russian fintech start-up processes card payments, stores customers' personal data and sells a white-label app to European banks. Which frameworks and requirements apply, and how would you organise them?

Possible answer: PCI DSS v4.0.1 for card data (scope minimised with tokenisation); 152-FZ and FSTEC order No. 21 for personal data of Russian customers (with data localisation of Russian citizens' personal data in Russia); Bank of Russia requirements and GOST R 57580 if it's a regulated financial organisation; for EU bank customers, their DORA obligations will flow down as contractual ICT third-party requirements, and GDPR if processing EU residents' data. Organise with an ISO 27001 ISMS as the backbone, a unified control map linking each control to PCI DSS, 152-FZ/FSTEC, GOST and DORA-driven contract clauses, and evidence collected once.

## Summary

- ISO 27001 defines a certifiable ISMS with 93 Annex A controls; NIST CSF 2.0 organises outcomes in six functions including Govern; CIS Controls prioritise technical safeguards; SOC 2 attests controls to customers.
- Frameworks overlap; a unified control map lets you implement and test once for many.
- Choose a primary framework from customer, market, size and sector needs, and add national and sector requirements.

## Key terms

- **Framework:** A structured set of practices or outcomes.
- **ISMS:** Information security management system.
- **Annex A:** The ISO 27001 list of reference controls.
- **Control mapping (crosswalk):** Linking equivalent requirements across frameworks.
- **Implementation Group:** CIS prioritisation level by organisational maturity.
- **Attestation:** An independent auditor's opinion on controls (SOC 2).
