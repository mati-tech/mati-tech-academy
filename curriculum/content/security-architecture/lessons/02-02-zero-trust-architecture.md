---
title: Zero trust architecture
module: 2
position: 2
minutes: 40
objectives:
  - Explain zero trust principles and components
  - Design policy enforcement around identity and device
  - Plan a zero trust migration
skills: [security-architecture-design, identity-data-protection-architecture]
sources:
  - title: "NIST SP 800-207: Zero Trust Architecture"
    url: https://csrc.nist.gov/pubs/sp/800/207/final
  - title: "CISA: Zero Trust Maturity Model v2.0"
    url: https://www.cisa.gov/zero-trust-maturity-model
  - title: "Google: BeyondCorp research papers"
    url: https://cloud.google.com/beyondcorp
---

## Why this matters

The traditional model trusted anything inside the corporate network: once past the VPN or firewall, users and attackers could reach almost everything. With cloud services, remote work and phishing, that perimeter no longer exists in practice. **Zero trust** replaces "trusted network" with "verify every request, explicitly, every time", based on identity, device health and context. Google's BeyondCorp, which let employees work without a VPN, popularised it; NIST SP 800-207 defined it.

## Principles

- **No implicit trust** from network location.
- **Authenticate and authorise every request** to every resource, using identity (user and workload), device posture and context (location, time, behaviour risk).
- **Least privilege per session**: access to a specific resource, not a network.
- **Assume breach**: segment, encrypt, monitor, limit blast radius.
- **Continuous evaluation**: decisions can change during a session (device becomes non-compliant, risk rises).

## Components (NIST SP 800-207)

- **Policy decision point (PDP)**: the **policy engine** decides; the **policy administrator** sets up or tears down the session.
- **Policy enforcement point (PEP)**: gateways, proxies, agents in front of resources that allow or block.
- **Signals**: identity provider, device management (MDM/EDR posture), threat intelligence, activity logs, data classification.

A miniature policy engine:

```python
def decide(req):
    reasons = []
    if not req["mfa"]:
        return "deny", ["no MFA"]
    if req["resource_sensitivity"] == "high" and req["mfa_method"] not in ("fido2", "passkey"):
        return "deny", ["phishing-resistant MFA required for high-sensitivity resources"]
    if not req["device_managed"] or not req["device_compliant"]:
        if req["resource_sensitivity"] == "low":
            return "allow-limited", ["unmanaged device: web-only session, no downloads"]
        return "deny", ["managed, compliant device required"]
    if req["role"] not in req["allowed_roles"]:
        return "deny", ["role not authorised for this resource"]
    if req["risk"] == "high":
        return "step-up", ["unusual sign-in risk: re-authenticate"]
    return "allow", ["all checks passed (session re-evaluated every 15 minutes)"]

base = {"mfa": True, "mfa_method": "passkey", "device_managed": True, "device_compliant": True, "role": "finance", "risk": "low"}
cases = {
    "finance user, laptop, payroll system": {**base, "resource_sensitivity": "high", "allowed_roles": {"finance"}},
    "finance user, personal phone, payroll": {**base, "device_managed": False, "resource_sensitivity": "high", "allowed_roles": {"finance"}},
    "finance user, personal phone, intranet news": {**base, "device_managed": False, "resource_sensitivity": "low", "allowed_roles": {"finance", "all"}},
    "sales user, laptop, payroll": {**base, "role": "sales", "resource_sensitivity": "high", "allowed_roles": {"finance"}},
    "finance user, SMS code, payroll": {**base, "mfa_method": "sms", "resource_sensitivity": "high", "allowed_roles": {"finance"}},
    "finance user, laptop, odd location": {**base, "risk": "high", "resource_sensitivity": "high", "allowed_roles": {"finance"}},
}
for name, r in cases.items():
    d, why = decide(r)
    print(f"{name:44} -> {d:13} {'; '.join(why)}")
```

```text
finance user, laptop, payroll system         -> allow         all checks passed (session re-evaluated every 15 minutes)
finance user, personal phone, payroll        -> deny          managed, compliant device required
finance user, personal phone, intranet news  -> allow-limited unmanaged device: web-only session, no downloads
sales user, laptop, payroll                  -> deny          role not authorised for this resource
finance user, SMS code, payroll              -> deny          phishing-resistant MFA required for high-sensitivity resources
finance user, laptop, odd location           -> step-up       unusual sign-in risk: re-authenticate
```

In practice, the PDP is an identity provider's conditional access engine, a ZTNA service or an access proxy, and policies come from risk appetite and data classification.

## Implementation patterns

- **Identity-aware proxies / ZTNA** for internal web apps and SSH/RDP, replacing broad VPN access.
- **Conditional access** at the IdP for SaaS (device compliance, MFA strength, risk).
- **Micro-segmentation** and service-to-service **mTLS** with workload identity for east–west traffic (lesson 2.3).
- **Device trust** from MDM/EDR signals.
- **Continuous monitoring** feeding risk back into decisions.

## Migrating

Zero trust is a journey, not a product. CISA's Zero Trust Maturity Model describes five pillars (identity, devices, networks, applications and workloads, data) with cross-cutting visibility, automation and governance, at traditional, initial, advanced and optimal stages. A pragmatic order: strong identity and MFA → device inventory and compliance → move the most critical apps behind identity-aware access → segment networks and workloads → data-centric controls → automate and continuously evaluate. Keep legacy systems that can't do modern authentication behind gateways.

## Common mistakes

- **Buying "zero trust" tools** without changing architecture.
- **VPN replacement only**, leaving flat internal networks.
- **Ignoring devices**, so stolen credentials on any device work.
- **Policies so strict** people find workarounds.
- **Forgetting workloads** and service-to-service trust.

## Try it

A hospital wants to adopt zero trust. Clinical staff use shared workstations on wards; doctors need remote access to imaging; medical devices can't run agents. Sketch an approach.

Possible answer: identity first: individual accounts with fast badge-and-PIN or tap-to-log-in on shared workstations (usability matters on wards), phishing-resistant MFA for remote and admin access; device trust: managed, compliant workstations required for clinical systems, posture from EDR; remote imaging through an identity-aware proxy with device checks instead of full VPN; medical devices in isolated segments with only required flows (they can't run agents), monitored passively; prioritise the EHR and imaging systems; continuous monitoring with risk-based step-up; break-glass access procedures for emergencies.

## Summary

- Zero trust removes implicit network trust and verifies every request with identity, device and context, granting least-privilege, continuously evaluated access.
- Architecture: policy decision points (engine and administrator) and enforcement points, fed by identity, device, threat and data signals.
- Implement with ZTNA, conditional access, micro-segmentation, mTLS and device trust, migrating step by step through maturity pillars.

## Key terms

- **Zero trust:** A security model with no implicit trust based on location.
- **Policy decision point / enforcement point:** Where access is decided / enforced.
- **ZTNA:** Zero trust network access.
- **Device posture:** The health and compliance state of a device.
- **Step-up authentication:** Requiring stronger authentication for risky requests.
