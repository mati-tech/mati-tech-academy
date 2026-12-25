---
title: "Case study: securing a platform end to end"
module: 6
position: 1
minutes: 45
objectives:
  - Apply the course to a realistic platform
  - Prioritise controls by attack paths
  - Produce a target security architecture
skills: [security-architecture-design, identity-data-protection-architecture, security-architecture-assurance]
sources:
  - title: "CISA: Secure by Design"
    url: https://www.cisa.gov/securebydesign
  - title: "MITRE ATT&CK Enterprise matrix"
    url: https://attack.mitre.org/matrices/enterprise/
  - title: "NIST Cybersecurity Framework 2.0"
    url: https://www.nist.gov/cyberframework
---

## Why this matters

Real architecture work doesn't come in neat modules. A security architect faces one messy system with identity, network, data, cloud, suppliers and recovery all tangled together, and a limited budget. This case study pulls the course together: understand the platform, find the attack paths, and design a target architecture with a sensible order of work.

## The platform

**Zdorovo**, a fictional telemedicine company (400 staff), runs:

- a patient mobile app and web portal (appointments, video consultations, prescriptions, test results);
- a doctor portal used by 1,200 contracted doctors on their own devices;
- APIs on Kubernetes in a Russian cloud provider; a PostgreSQL database with health records; object storage with scans and test results;
- an on-premises office with AD, file shares and a call centre;
- integrations with laboratories (SFTP and APIs), pharmacies, a payment provider and an outsourced IT support company with VPN access.

Current state: AD and the cloud have separate admin accounts with password-only login; doctors use passwords and SMS codes; Kubernetes services share one database user; backups are in the same cloud account; logs stay in each system; the IT supplier has full VPN access.

## Finding the attack paths

Score each path by how easy it is now and how much damage it causes, then by how much each control would cut:

```python
paths = {  # path: (likelihood now 0-1 per year, impact 1-5)
    "Phished doctor account -> bulk download of patient records via doctor portal": (0.35, 5),
    "Compromised IT supplier -> VPN -> AD -> cloud admin -> delete backups and encrypt": (0.15, 5),
    "API object-level authorisation flaw -> other patients' test results": (0.20, 4),
    "Leaked cloud access key -> public object storage of scans": (0.10, 5),
    "Lab SFTP credentials stolen -> poisoned results files": (0.08, 3),
}
controls = {  # control: {path: fraction of likelihood removed}, cost in person-weeks
    "Phishing-resistant MFA + device checks for doctors and admins": ({0: 0.8, 1: 0.5}, 8),
    "Supplier access via ZTNA, least privilege, recorded sessions": ({1: 0.6}, 4),
    "Immutable backups in a separate account with separate admins": ({1: 0.7}, 3),
    "Authorisation library + tests for every API endpoint": ({2: 0.8}, 6),
    "Workload identity, no static keys, guardrails on public storage": ({3: 0.9}, 4),
    "Per-service DB users and field encryption of results": ({0: 0.2, 2: 0.3, 3: 0.3}, 6),
    "Bulk-access detection and alerting (central logging)": ({0: 0.4, 2: 0.3}, 5),
}
names = list(paths)
risk_now = {n: paths[n][0] * paths[n][1] for n in names}
print(f"total risk now: {sum(risk_now.values()):.2f}\n")
for c, (effects, cost) in sorted(controls.items(), key=lambda kv: -sum(risk_now[names[i]] * f for i, f in kv[1][0].items()) / kv[1][1]):
    cut = sum(risk_now[names[i]] * f for i, f in effects.items())
    print(f"{cut / cost:5.3f} risk cut per person-week  ({cut:4.2f} over {cost} wk)  {c}")
```

```text
total risk now: 4.04

0.222 risk cut per person-week  (1.78 over 8 wk)  Phishing-resistant MFA + device checks for doctors and admins
0.188 risk cut per person-week  (0.94 over 5 wk)  Bulk-access detection and alerting (central logging)
0.175 risk cut per person-week  (0.52 over 3 wk)  Immutable backups in a separate account with separate admins
0.123 risk cut per person-week  (0.74 over 6 wk)  Per-service DB users and field encryption of results
0.113 risk cut per person-week  (0.45 over 4 wk)  Workload identity, no static keys, guardrails on public storage
0.112 risk cut per person-week  (0.45 over 4 wk)  Supplier access via ZTNA, least privilege, recorded sessions
0.107 risk cut per person-week  (0.64 over 6 wk)  Authorisation library + tests for every API endpoint
```

This is a crude, additive model (real effects overlap), but it orders the work. Phishing-resistant MFA comes first: it removes the most risk (1.78 of 4.04) and the best risk per week, because the phished-doctor path is the biggest. Bulk-access detection is second, since it helps against two paths. Immutable backups come third by this measure, but they're cheap (3 weeks) and they're the main defence against the catastrophic ransomware path, where impact is irreversible; architects often pull such controls forward because the model treats a destroyed company the same as a bad year. The remaining controls are close together (0.107–0.123) and can be ordered by dependencies and team capacity.

## Target architecture

- **Identity**: one workforce IdP federated with AD; phishing-resistant MFA (passkeys) for staff and doctors, with conditional access (doctors' devices checked via a lightweight posture agent or browser isolation for unmanaged ones); separate tiered admin accounts with just-in-time elevation; patient accounts in a CIAM platform with passkeys and risk-based checks.
- **Network**: ZTNA for the doctor portal's admin functions and for the IT supplier; office segmented (users, servers, management); Kubernetes network policies and mTLS.
- **Applications**: API gateway with rate limits; shared authorisation library with object-level checks and tests; backend-for-frontend for the web portal.
- **Data**: classification (health records = restricted); per-service DB users; field-level encryption of results with a dedicated KMS key; presigned URLs (valet key) for scans; data localised in Russia per 152-FZ.
- **Cloud**: landing zone with separate accounts for production, security logs and backups; guardrails against public storage and static keys; policy as code in CI.
- **Detection**: central immutable logging (IdP, cloud audit, Kubernetes, DB access, app audit); detections for bulk access, new admins, MFA anomalies, backup deletion attempts; MDR service for 24/7 coverage.
- **Resilience**: immutable backups in a separate account; tested restore of the clinical platform within the RTO; offline runbooks.
- **Third parties**: scoped, signed integrations with labs and pharmacies; supplier contracts with notification and security requirements.

## Common mistakes

- **Trying to do everything at once** with no order.
- **Starting with tools** rather than attack paths.
- **Forgetting the human workflow** (doctors between appointments won't tolerate slow logins; passkeys are faster than SMS).
- **No metrics** to show progress.
- **Ignoring regulatory requirements** for health data.

## Try it

Zdorovo's board asks: "What should we do in the next 90 days with a team of three?" Answer in five bullet points.

Possible answer: (1) phishing-resistant MFA for all admins immediately, and a passkey rollout for doctors starting with a pilot group (the biggest risk reduction); (2) immutable backups in a separate account with separate admins, and a test restore of the clinical database (cheap protection against the catastrophic path); (3) supplier access moved to ZTNA with least privilege, MFA and recording; (4) remove static cloud keys and enable guardrails against public storage; (5) central logging of IdP, cloud audit and database access with three detections (bulk record access, new admin, backup deletion). Report progress with risk reduction and coverage metrics.

## Summary

- Start from the platform and its attack paths to crown jewels, scoring likelihood and impact.
- Order controls by risk reduction per effort, protecting first against catastrophic paths with cheap, high-leverage controls.
- Describe a target architecture across identity, network, applications, data, cloud, detection, resilience and third parties, and plan the route there.

## Key terms

- **Attack path:** A sequence of steps an attacker could take to reach a goal.
- **Target architecture:** The intended future security design.
- **Risk reduction per effort:** A way to prioritise controls by value for cost.
- **MDR:** Managed detection and response service.
