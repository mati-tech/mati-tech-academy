---
title: Configuration profiles and policies
module: 2
position: 1
minutes: 35
objectives:
  - Use configuration profiles, CSPs and Group Policy
  - Apply security baselines
  - Resolve policy conflicts
skills: [endpoint-provisioning-configuration]
sources:
  - title: "Microsoft Learn: Configuration service provider (CSP) reference"
    url: https://learn.microsoft.com/en-us/windows/client-management/mdm/configuration-service-provider-reference
  - title: "Microsoft Learn: Intune settings catalog"
    url: https://learn.microsoft.com/en-us/mem/intune/configuration/settings-catalog
  - title: "Microsoft Learn: Security baselines in Intune"
    url: https://learn.microsoft.com/en-us/mem/intune/protect/security-baselines
---

## Why this matters

Hundreds of settings decide how a device behaves: screen lock, Wi-Fi, VPN, browser homepage, USB storage, password rules, certificates, Windows Hello, telemetry. Set them by hand and every device ends up different. **Policies** apply the same settings to every device in a group, prove what's configured, and change everything at once when needed.

## How settings reach devices

- **Group Policy (GPO)**: AD-based, applied at startup/logon and every ~90 minutes on the domain network; thousands of settings via ADMX templates; settings written mostly to the registry.
- **MDM configuration profiles**: delivered over the internet through the OS management channel. On Windows, settings map to **CSPs** (configuration service providers) such as `./Device/Vendor/MSFT/Policy/Config/DeviceLock/MinDevicePasswordLength`. On Apple devices, profiles are **.mobileconfig** payloads; on Android, managed configurations via Android Enterprise.
- **Settings catalog** (Intune) exposes thousands of settings in one searchable place; **ADMX ingestion** imports Group Policy templates for third-party apps.
- **Scripts and remediations** (lesson 2.2) cover what policies can't.

## Assignment and targeting

Policies are assigned to **groups** of users or devices:

- Device groups for settings that should apply regardless of who signs in (encryption, firewall).
- User groups for settings that follow a person (email profile, VPN for a department).
- **Dynamic groups** based on attributes (OS, model, department, enrolment profile) keep membership current automatically.
- **Filters** (for example, only Windows 11, only corporate-owned) narrow assignments.
- **Exclusions** for exceptions; keep them few and documented.

## Security baselines

Instead of choosing hundreds of security settings from scratch, start from a **baseline**: Microsoft security baselines (built into Intune and as GPO packages), **CIS Benchmarks** (Level 1 for most devices, Level 2 for high security), DISA STIGs (US defence), or national requirements (in Russia, FSTEC guidance for certain systems). Then document **deviations** with reasons, because some settings break business apps.

## Conflicts

When two policies set the same setting differently, results depend on the platform: on Intune most conflicting settings report as "Conflict" and neither applies reliably; on Group Policy, the last applied (by link order: local, site, domain, OU, and enforcement) wins. When both GPO and MDM configure a Windows device, the **MDMWinsOverGP** setting decides for supported policies.

A small conflict checker over exported policy settings:

```python
from collections import defaultdict

policies = {
    "Baseline - Windows 11 security": {"MinDevicePasswordLength": 12, "DevicePasswordExpiration": 0, "AllowRemovableStorage": False, "FirewallEnabled": True},
    "Finance - extra controls": {"MinDevicePasswordLength": 14, "ScreenLockTimeoutMin": 5},
    "Legacy GPO - Default Domain": {"MinDevicePasswordLength": 8, "DevicePasswordExpiration": 90, "ScreenLockTimeoutMin": 15},
    "Engineering - USB allowed": {"AllowRemovableStorage": True},
}
assigned = {"finance-laptop-17": ["Baseline - Windows 11 security", "Finance - extra controls", "Legacy GPO - Default Domain"],
            "eng-ws-04": ["Baseline - Windows 11 security", "Engineering - USB allowed", "Legacy GPO - Default Domain"]}

for device, names in assigned.items():
    values = defaultdict(dict)
    for n in names:
        for setting, v in policies[n].items():
            values[setting][n] = v
    print(device)
    for setting, by_policy in sorted(values.items()):
        if len(set(by_policy.values())) > 1:
            print(f"  CONFLICT {setting}: " + "; ".join(f"{p} = {v}" for p, v in by_policy.items()))
```

```text
finance-laptop-17
  CONFLICT DevicePasswordExpiration: Baseline - Windows 11 security = 0; Legacy GPO - Default Domain = 90
  CONFLICT MinDevicePasswordLength: Baseline - Windows 11 security = 12; Finance - extra controls = 14; Legacy GPO - Default Domain = 8
  CONFLICT ScreenLockTimeoutMin: Finance - extra controls = 5; Legacy GPO - Default Domain = 15
eng-ws-04
  CONFLICT AllowRemovableStorage: Baseline - Windows 11 security = False; Engineering - USB allowed = True
  CONFLICT DevicePasswordExpiration: Baseline - Windows 11 security = 0; Legacy GPO - Default Domain = 90
  CONFLICT MinDevicePasswordLength: Baseline - Windows 11 security = 12; Legacy GPO - Default Domain = 8
```

The Finance conflict on screen lock (5 vs 15 minutes) is exactly the kind of thing users notice first. Fixes: retire the legacy GPO settings that MDM now owns, make the Finance policy the only source for its stricter values (and exclude Finance devices from the generic setting, or use a single tiered policy), and decide whether Engineering's USB exception is a documented deviation. Modern guidance (NIST SP 800-63B, Microsoft) also says **don't force periodic password expiry**; the legacy 90-day expiration should go.

## Good policy hygiene

- **Naming convention**: `Platform - Purpose - Scope - Version` (for example `Win - Security baseline - All - v3`).
- **Few, layered policies** rather than many overlapping ones.
- **Pilot groups** before broad assignment (lesson 6.2).
- **Document** each policy's purpose, owner and deviations.
- **Review** periodically; remove settings no longer needed.
- **Monitor** deployment status: succeeded, error, conflict, not applicable.

## Common mistakes

- **GPO and MDM both configuring** the same settings.
- **Assigning to "All devices"** without testing.
- **Hundreds of tiny policies** nobody can understand.
- **Copying baselines blindly** and breaking line-of-business apps.
- **Keeping outdated rules** like forced password expiry.

## Try it

After moving to Intune, users complain that their screen locks after 5 minutes even though the policy says 15. How do you find the cause?

Possible answer: check the device's policy report in Intune for conflicts on the screen lock setting; check which groups the device and user belong to (another policy, perhaps a security baseline, sets 5 minutes); on the device, check applied GPOs (`gpresult /h`) for a legacy setting, and the MDM diagnostic report (Settings → Accounts → Access work or school → Export) for MDM values; resolve by having one policy own the setting.

## Summary

- Settings reach devices through Group Policy, MDM profiles (CSPs, .mobileconfig, Android Enterprise) and scripts; assign to user or device groups with dynamic membership and filters.
- Start from security baselines (Microsoft, CIS) and document deviations.
- Detect and remove conflicts, especially between GPO and MDM; keep policies few, named, documented, piloted and reviewed.

## Key terms

- **Configuration profile:** A set of settings delivered by MDM.
- **CSP:** Configuration service provider, the Windows MDM settings interface.
- **Settings catalog:** Intune's searchable list of settings.
- **Security baseline:** A recommended set of security settings.
- **Dynamic group:** A group with membership based on rules.
- **Policy conflict:** Two policies setting different values for one setting.
