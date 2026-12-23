---
title: GRC tools and automation
module: 6
position: 1
minutes: 35
objectives:
  - Use GRC platforms
  - Automate evidence collection
  - Map controls to multiple frameworks in code
skills: [compliance-audit]
sources:
  - title: "NIST OSCAL: Open Security Controls Assessment Language"
    url: https://pages.nist.gov/OSCAL/
  - title: "CISO Assistant (open-source GRC)"
    url: https://github.com/intuitem/ciso-assistant-community
  - title: "Open Policy Agent documentation"
    url: https://www.openpolicyagent.org/docs/latest/
---

## Why this matters

GRC programmes drown in spreadsheets: risk registers emailed around, evidence screenshots collected by hand before each audit, the same questionnaire answered from scratch for every customer. That's slow, error-prone and tells you about compliance once a year. **Automation** collects evidence continuously from the systems themselves, checks controls daily, and turns compliance from an annual scramble into a dashboard.

## GRC platforms

GRC tools hold the control library and framework mappings, risks, policies, assessments, audits, findings and evidence in one place, with workflows and reports. Options range from enterprise suites (ServiceNow IRM, Archer, OneTrust) and compliance-automation SaaS (Vanta, Drata, Secureframe, which connect to cloud and HR systems) to open-source tools (CISO Assistant, Eramba) and, in Russia, domestic GRC and security management products. Choose by: frameworks supported, integrations with your stack, workflow fit, data location requirements and cost. A tool doesn't create a programme; it makes a working one efficient.

## Controls as code

Many controls can be checked automatically from configuration and logs. A small evidence collector over exported data (in practice from cloud APIs, the identity provider, MDM and the vulnerability scanner):

```python
import json
from datetime import date

today = date(2026, 12, 23)
idp_users = [  # exported from the identity provider
    {"user": "ivanova", "mfa": "fido2", "admin": True, "last_login": "2026-12-22", "status": "active"},
    {"user": "petrov", "mfa": "sms", "admin": True, "last_login": "2026-12-20", "status": "active"},
    {"user": "kim", "mfa": None, "admin": False, "last_login": "2026-12-21", "status": "active"},
    {"user": "smirnov", "mfa": "totp", "admin": False, "last_login": "2026-08-02", "status": "active"},
]
hr_leavers = ["smirnov"]
buckets = [{"name": "prod-backups", "public": False, "encrypted": True, "object_lock": True},
           {"name": "marketing-assets", "public": True, "encrypted": True, "object_lock": False},
           {"name": "customer-exports", "public": True, "encrypted": False, "object_lock": False}]

checks = [
    ("AC-01", "Admins use phishing-resistant MFA", [u["user"] for u in idp_users if u["admin"] and u["mfa"] != "fido2"],
     {"ISO 27001": "A.8.5", "NIST CSF 2.0": "PR.AA-03", "PCI DSS 4.0": "8.4.2"}),
    ("AC-02", "All active users have MFA", [u["user"] for u in idp_users if u["status"] == "active" and not u["mfa"]],
     {"ISO 27001": "A.8.5", "CIS v8.1": "6.3"}),
    ("AC-03", "Leavers disabled", [u["user"] for u in idp_users if u["user"] in hr_leavers and u["status"] == "active"],
     {"ISO 27001": "A.5.18", "NIST CSF 2.0": "PR.AA-05"}),
    ("DP-01", "No public bucket holds customer data", [b["name"] for b in buckets if b["public"] and "customer" in b["name"]],
     {"ISO 27001": "A.8.3", "152-FZ": "art. 19"}),
    ("DP-02", "Storage encrypted at rest", [b["name"] for b in buckets if not b["encrypted"]],
     {"ISO 27001": "A.8.24", "PCI DSS 4.0": "3.5.1"}),
    ("BC-01", "Backups immutable", [b["name"] for b in buckets if "backup" in b["name"] and not b["object_lock"]],
     {"ISO 27001": "A.8.13", "NIST CSF 2.0": "PR.DS-11"}),
]
results = []
for cid, desc, failures, refs in checks:
    status = "PASS" if not failures else "FAIL"
    results.append({"control": cid, "status": status, "failures": failures, "maps_to": refs, "collected": today.isoformat()})
    print(f"{cid} {status}  {desc:40} {', '.join(failures) if failures else ''}")
print(f"\n{sum(r['status'] == 'PASS' for r in results)}/{len(results)} automated checks passing")
print("evidence record example:", json.dumps(results[0], ensure_ascii=False))
```

```text
AC-01 FAIL  Admins use phishing-resistant MFA        petrov
AC-02 FAIL  All active users have MFA                kim
AC-03 FAIL  Leavers disabled                         smirnov
DP-01 FAIL  No public bucket holds customer data     customer-exports
DP-02 FAIL  Storage encrypted at rest                customer-exports
BC-01 PASS  Backups immutable                        

1/6 automated checks passing
evidence record example: {"control": "AC-01", "status": "FAIL", "failures": ["petrov"], "maps_to": {"ISO 27001": "A.8.5", "NIST CSF 2.0": "PR.AA-03", "PCI DSS 4.0": "8.4.2"}, "collected": "2026-12-23"}
```

Each result is dated evidence mapped to several frameworks; failures become tickets for owners; history shows that controls operated continuously, which is exactly what a SOC 2 Type II or ISO surveillance audit wants to see. Standards like NIST's **OSCAL** express control catalogues, system security plans and assessment results in machine-readable formats, and policy engines (Open Policy Agent, cloud-native policy services, Kubernetes admission controllers) **prevent** non-compliant configurations instead of only detecting them.

## What to automate first

- Identity: MFA coverage, admin accounts, leavers disabled, access review reminders and evidence.
- Cloud and infrastructure configuration: public storage, encryption, logging enabled, security groups.
- Endpoint compliance: encryption, EDR health, patch level (from MDM, as in the endpoint course).
- Vulnerability management: SLA tracking from scanner to tickets.
- Training and policy acknowledgement from the HR/LMS system.
- Questionnaire responses from a maintained answer library.

Keep humans for judgement: risk assessments, exceptions, design reviews, interpreting results.

## Common mistakes

- **Buying a GRC tool** before defining the processes.
- **Automating evidence collection for controls nobody operates.**
- **Checks without owners**, producing red dashboards nobody acts on.
- **Scripts with broad credentials** (use read-only, least-privilege access, lesson 5.2 of the endpoint course).
- **Trusting automation blindly** without spot-checking what it measures.

## Try it

You're preparing for a first SOC 2 Type II audit with a six-month observation period. Which five automated evidence feeds would you set up first, and why?

Possible answer: (1) identity provider: MFA status, admin list, account creation and disabling compared with HR joiners/leavers (access controls are heavily tested); (2) quarterly access review records from the IGA or review tool; (3) cloud configuration checks (encryption, logging, public exposure) with daily history; (4) change management: pull requests with approvals and deployment logs from CI/CD (change control); (5) vulnerability scanner findings with remediation tickets and SLA compliance. Each produces dated, system-generated evidence across the whole period, reducing sampling pain and showing continuous operation.

## Summary

- GRC platforms centralise controls, mappings, risks, policies, audits and evidence; choose by framework support, integrations and fit.
- Controls as code check configurations continuously, produce dated evidence mapped to many frameworks, and turn failures into tickets; OSCAL and policy engines standardise and enforce.
- Automate identity, configuration, endpoint, vulnerability and training evidence first; keep humans for judgement.

## Key terms

- **GRC platform:** Software managing governance, risk and compliance data and workflows.
- **Continuous control monitoring:** Automated, ongoing checking of controls.
- **Controls as code:** Expressing control checks as executable rules.
- **OSCAL:** NIST's machine-readable format for control and assessment information.
- **Policy engine:** A system that evaluates and enforces rules on configurations or requests.
