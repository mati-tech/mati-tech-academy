---
title: Zero trust and conditional access
module: 6
position: 2
minutes: 30
objectives:
  - Explain zero-trust principles
  - Design conditional access policies
  - Plan an IAM improvement roadmap
skills: [identity-security-operations, access-control-design]
sources:
  - title: "NIST SP 800-207: Zero Trust Architecture"
    url: https://csrc.nist.gov/pubs/sp/800/207/final
  - title: "CISA Zero Trust Maturity Model"
    url: https://www.cisa.gov/zero-trust-maturity-model
  - title: "Microsoft: Conditional Access overview"
    url: https://learn.microsoft.com/en-us/entra/identity/conditional-access/overview
---

## Why this matters

Zero trust is the strategy that pulls this whole course together: every access request is checked on its own merits, using identity, device and context, no matter where it comes from. **Conditional access** is how identity providers put that into practice. It's also the term you'll meet in job descriptions and security roadmaps.

## Zero-trust principles

NIST SP 800-207 describes zero trust as removing **implicit trust** based on network location. In practice:

1. **Verify explicitly**: authenticate and authorise every request using all available signals (user, device health, location, behaviour, data sensitivity).
2. **Use least privilege**: just-in-time and just-enough access, short sessions.
3. **Assume breach**: segment access, encrypt everything, monitor continuously and limit blast radius.

A **policy decision point** (the IdP's policy engine) decides; **policy enforcement points** (the app, a proxy, a VPN replacement such as an identity-aware proxy) enforce. The CISA maturity model tracks five pillars: identity, devices, networks, applications and workloads, and data.

## Conditional access

Policies take the form **if** (signals) **then** (grant, require something, or block):

```python
POLICIES = [   # evaluated together; the strictest outcome wins
    {"name": "Block legacy authentication", "if": lambda r: r["client"] == "legacy", "then": "block"},
    {"name": "Block high sign-in risk", "if": lambda r: r["risk"] == "high", "then": "block"},
    {"name": "Admins need phishing-resistant MFA", "if": lambda r: r["admin"], "then": "require_passkey"},
    {"name": "Finance app needs a compliant device", "if": lambda r: r["app"] == "finance" and not r["device_compliant"], "then": "block"},
    {"name": "MFA outside the office network", "if": lambda r: r["network"] != "office", "then": "require_mfa"},
    {"name": "Medium risk: MFA and password change", "if": lambda r: r["risk"] == "medium", "then": "require_mfa"},
]
STRICTNESS = ["allow", "require_mfa", "require_passkey", "block"]

def decide(request):
    outcome, reasons = "allow", []
    for p in POLICIES:
        if p["if"](request):
            reasons.append(p["name"])
            if STRICTNESS.index(p["then"]) > STRICTNESS.index(outcome):
                outcome = p["then"]
    return outcome, reasons

base = {"client": "browser", "risk": "low", "admin": False, "app": "crm", "device_compliant": True, "network": "office"}
cases = {
    "office, CRM": {},
    "home, CRM": {"network": "home"},
    "admin from home": {"admin": True, "network": "home"},
    "finance on personal laptop": {"app": "finance", "device_compliant": False},
    "old IMAP mail client": {"client": "legacy"},
    "risky sign-in, medium": {"risk": "medium", "network": "home"},
}
for name, change in cases.items():
    outcome, reasons = decide({**base, **change})
    print(f"{name:28} -> {outcome:15} {reasons}")
```

```text
office, CRM                  -> allow           []
home, CRM                    -> require_mfa     ['MFA outside the office network']
admin from home              -> require_passkey ['Admins need phishing-resistant MFA', 'MFA outside the office network']
finance on personal laptop   -> block           ['Finance app needs a compliant device']
old IMAP mail client         -> block           ['Block legacy authentication']
risky sign-in, medium        -> require_mfa     ['MFA outside the office network', 'Medium risk: MFA and password change']
```

The office exception shows location as a signal; true zero trust gives the office network no special trust, and many organisations require MFA everywhere.

Good practice when rolling out policies:

- Start in **report-only** mode to see the impact, then enforce.
- **Exclude break-glass accounts** (and monitor them instead).
- Cover **all apps** by default rather than listing apps one by one.
- Combine signals: user risk, sign-in risk, device compliance (from MDM), location, app sensitivity.
- Use **continuous access evaluation** where supported, so revoking a user or detecting risk ends sessions within minutes rather than at token expiry.

## Beyond the VPN

Traditional VPNs put a user "on the network" with broad reach. **Zero-trust network access (ZTNA)** and identity-aware proxies (Cloudflare Access, Zscaler Private Access, Google BeyondCorp, Teleport) connect a verified user and device to **one application at a time**, checking policy on every request.

## An IAM roadmap

Organisations usually improve in this order:

1. **Foundations**: one IdP with SSO for all apps, MFA for everyone, legacy authentication blocked, break-glass accounts.
2. **Privilege**: admin inventory, separate admin accounts, phishing-resistant MFA for admins, just-in-time elevation, tiering.
3. **Lifecycle**: HR-driven provisioning with SCIM, automatic leaver processing, access reviews.
4. **Context**: device compliance, risk-based conditional access, ZTNA replacing VPN.
5. **Machines and data**: workload identity federation, secrets management, fine-grained authorisation, continuous monitoring.

## Common mistakes

- **Treating zero trust as a product** you can buy rather than a strategy.
- **Enforcing new policies without report-only testing**, locking out the company.
- **Policies full of exclusions** that attackers can use.
- **Ignoring devices**: a valid user on an infected laptop is still a risk.
- **Leaving legacy authentication enabled.**

## Try it

Design three conditional access policies for a 50-person company that uses Microsoft 365 and a finance SaaS app.

Possible answer: (1) block legacy authentication for all users; (2) require MFA for all users and all apps, and phishing-resistant MFA for admins; (3) allow the finance app only from compliant, company-managed devices, and block sign-ins with high risk. Exclude two monitored break-glass accounts and test in report-only mode first.

## Summary

- Zero trust removes implicit network trust: verify explicitly, use least privilege, assume breach.
- Conditional access applies if–then policies on identity, device, risk, location and app; the strictest outcome wins.
- Roll out in report-only mode, cover all apps, exclude break-glass, and follow a roadmap from foundations to machines and data.

## Key terms

- **Zero trust:** A security model with no implicit trust based on network location.
- **Conditional access:** Policies that grant, challenge or block access based on signals.
- **Policy decision point (PDP):** The component that decides on access.
- **Policy enforcement point (PEP):** The component that enforces the decision.
- **ZTNA:** Zero-trust network access to individual applications.
- **Continuous access evaluation:** Re-checking access during a session when conditions change.
