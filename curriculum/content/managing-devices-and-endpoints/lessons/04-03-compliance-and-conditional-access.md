---
title: Compliance and conditional access
module: 4
position: 3
minutes: 35
objectives:
  - Define compliance policies
  - Tie device health to access with conditional access
  - Report on compliance
skills: [endpoint-security-compliance]
sources:
  - title: "Microsoft Learn: Device compliance policies in Intune"
    url: https://learn.microsoft.com/en-us/mem/intune/protect/device-compliance-get-started
  - title: "Microsoft Learn: Conditional Access overview"
    url: https://learn.microsoft.com/en-us/entra/identity/conditional-access/overview
  - title: "NIST SP 800-207: Zero Trust Architecture"
    url: https://csrc.nist.gov/pubs/sp/800/207/final
---

## Why this matters

Configuring devices securely is only half the job; the other half is making sure **unhealthy devices can't reach company data**. A stolen password used from an unmanaged laptop, or an employee's PC with encryption switched off and three months of missing patches, shouldn't get the same access as a healthy corporate device. **Compliance policies** define "healthy"; **conditional access** enforces it at sign-in. This is a core part of **zero trust**: never trust by network location, always verify user and device.

## Compliance policies

A compliance policy lists conditions a device must meet, for example:

- Minimum OS version (and build, for patch level).
- Encryption enabled (BitLocker, FileVault).
- Secure boot, code integrity, TPM.
- Firewall and antivirus on; EDR **machine risk score** at or below "low".
- Password/PIN required; not jailbroken or rooted (mobile).
- Checked in recently.

Each condition has **actions for non-compliance**: mark non-compliant immediately or after a **grace period**, notify the user by email or push notification with fix instructions, and eventually retire the device if it stays non-compliant.

## Conditional access

At sign-in, the identity provider evaluates **signals** and applies **controls**:

- Signals: user and group, application, device platform, **device compliance** or hybrid-join state, location, sign-in risk and user risk.
- Controls: block, require MFA (phishing-resistant for admins), require a compliant device, require an approved app with app protection (lesson 2.3), session limits (no downloads on unmanaged devices).

An evaluation model showing how compliance and policies combine into a decision:

```python
from datetime import date

def compliance(d, today=date(2026, 12, 23)):
    issues = []
    if d["platform"] == "windows" and d["os_build"] < (26100, 7462): issues.append("OS below required patch level")
    if not d["encrypted"]: issues.append("disk not encrypted")
    if not d["av_on"]: issues.append("antivirus off")
    if d["edr_risk"] not in ("none", "low"): issues.append(f"EDR risk {d['edr_risk']}")
    if (today - d["last_checkin"]).days > 7: issues.append("no check-in for over 7 days")
    return not issues, issues

def access_decision(user, device, app):
    if device is None:                                         # unmanaged or personal device
        if app == "email" and user["uses_approved_app"]: return "allow (approved app with app protection, MFA)"
        if app == "intranet": return "allow web-only session, downloads blocked, MFA"
        return "block: managed device required"
    ok, issues = compliance(device)
    if not ok: return "block: device non-compliant (" + "; ".join(issues) + ")"
    return "allow (compliant device, MFA" + (", phishing-resistant" if user["admin"] else "") + ")"

alice = {"admin": False, "uses_approved_app": True}
bob = {"admin": True, "uses_approved_app": False}
healthy = {"platform": "windows", "os_build": (26100, 7462), "encrypted": True, "av_on": True, "edr_risk": "low", "last_checkin": date(2026, 12, 22)}
stale = {**healthy, "os_build": (26100, 4061), "encrypted": False, "last_checkin": date(2026, 11, 30)}
risky = {**healthy, "edr_risk": "high"}

cases = [("alice, corporate laptop, CRM", alice, healthy, "crm"),
         ("alice, old laptop, CRM", alice, stale, "crm"),
         ("alice, personal phone, email", alice, None, "email"),
         ("bob, personal laptop, admin portal", bob, None, "admin-portal"),
         ("bob, laptop with EDR alert, admin portal", bob, risky, "admin-portal"),
         ("bob, corporate laptop, admin portal", bob, healthy, "admin-portal")]
for label, u, d, app in cases:
    print(f"{label:42} -> {access_decision(u, d, app)}")
```

```text
alice, corporate laptop, CRM               -> allow (compliant device, MFA)
alice, old laptop, CRM                     -> block: device non-compliant (OS below required patch level; disk not encrypted; no check-in for over 7 days)
alice, personal phone, email               -> allow (approved app with app protection, MFA)
bob, personal laptop, admin portal         -> block: managed device required
bob, laptop with EDR alert, admin portal   -> block: device non-compliant (EDR risk high)
bob, corporate laptop, admin portal        -> allow (compliant device, MFA, phishing-resistant)
```

The build numbers and rules are illustrative; real policies read OS versions, encryption, EDR risk and check-in state from the MDM and EDR, and the identity provider (Entra ID, Okta, or others) makes the decision in milliseconds at sign-in.

## Rolling out safely

Conditional access can lock everyone out if misconfigured:

- Start in **report-only mode** and review what would have been blocked.
- Keep **emergency access ("break-glass") accounts** excluded from policies, with strong credentials stored offline and alerts on use.
- Give users a **grace period** and clear self-service fixes ("update Windows", "turn on encryption") before blocking.
- Roll out by group, starting with IT.
- Monitor sign-in logs for failures and tickets.

## Reporting

Report compliance by **reason** (which conditions fail most), by department and over time; track time-to-compliance after new devices enrol or after Patch Tuesday; investigate devices permanently non-compliant (often abandoned or broken). Compliance percentages are also audit evidence for ISO 27001, SOC 2 and regulators.

## Common mistakes

- **Compliance policies without conditional access**, so "non-compliant" changes nothing.
- **Blocking immediately** without grace periods or user guidance.
- **No break-glass accounts**, risking a full lockout.
- **Allowing legacy authentication protocols** that bypass conditional access (basic auth for IMAP/POP/SMTP).
- **Trusting the office network** as if location proved safety.

## Try it

The CFO complains that she can't open email on her new personal iPad, while her assistant can. What do you check?

Possible answer: the sign-in logs for her account show which conditional access policy blocked access and why; likely her iPad is using the built-in Mail app instead of the approved Outlook app (policy requires an approved app with app protection), or she's in a group with a stricter policy (executives requiring compliant devices). Explain the policy, help her install Outlook and sign in, or enrol the iPad if executive policy requires managed devices; don't create a personal exception without security approval.

## Summary

- Compliance policies define device health (OS level, encryption, security tools, EDR risk, check-in) with grace periods and user notifications.
- Conditional access combines user, app, device, location and risk signals to allow, require MFA or app protection, limit sessions, or block, in line with zero trust.
- Roll out in report-only mode with break-glass accounts and grace periods; report compliance by reason and over time.

## Key terms

- **Compliance policy:** Conditions a device must meet to be considered healthy.
- **Conditional access:** Access decisions based on signals at sign-in.
- **Zero trust:** Verifying every access explicitly rather than trusting network location.
- **Grace period:** Time allowed to fix non-compliance before enforcement.
- **Report-only mode:** Evaluating a policy without enforcing it.
- **Break-glass account:** An emergency administrator account excluded from normal policies.
