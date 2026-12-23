---
title: Hardening endpoints
module: 4
position: 1
minutes: 35
objectives:
  - Apply CIS and vendor baselines
  - Configure BitLocker and FileVault
  - Manage local admin rights and LAPS
skills: [endpoint-security-compliance]
sources:
  - title: "CIS Benchmarks"
    url: https://www.cisecurity.org/cis-benchmarks
  - title: "Microsoft Learn: BitLocker overview"
    url: https://learn.microsoft.com/en-us/windows/security/operating-system-security/data-protection/bitlocker/
  - title: "Microsoft Learn: Windows LAPS overview"
    url: https://learn.microsoft.com/en-us/windows/security/identity-protection/windows-laps/windows-laps-overview
---

## Why this matters

A default operating system installation is built for compatibility, not security. **Hardening** removes what attackers rely on: unencrypted disks that leak data when a laptop is stolen, users with admin rights who can install malware, the same local administrator password on every PC (letting one compromise spread to all), old protocols and unnecessary features. Most of this is configuration, not extra products.

## The high-value controls

| Control | What it prevents | How |
|---|---|---|
| **Full-disk encryption** | Data theft from lost or stolen devices | BitLocker (Windows) with TPM, FileVault (macOS), LUKS (Linux); recovery keys escrowed to the directory/MDM |
| **No standing local admin** | Malware installing itself, users disabling security | Standard user accounts; managed elevation for approved tasks |
| **Unique local admin passwords** | Lateral movement with one shared password ("pass the hash") | **Windows LAPS** rotates a unique password per device, stored in AD or Entra ID |
| **Secure boot, TPM, VBS** | Bootkits, credential theft from memory | UEFI Secure Boot, Credential Guard, memory integrity (HVCI) |
| **Attack surface reduction** | Macro malware, script abuse | Block Office macros from the internet, ASR rules, application control (WDAC/App Control, AppLocker) |
| **Firewall on all profiles** | Network attacks and lateral movement | Windows Firewall, macOS firewall, ufw |
| **Remove legacy** | Old protocol attacks | Disable SMBv1, NTLMv1, LLMNR/NetBIOS where possible, old TLS versions |
| **Screen lock and sign-in** | Opportunistic access | Short lock timeouts, Windows Hello for Business or passkeys |

## Baselines and checking

Benchmarks such as **CIS** describe hundreds of settings with rationale and audit steps; tools (CIS-CAT, Microsoft Defender vulnerability management, Intune baselines, OpenSCAP on Linux) check devices against them. A tiny version of a compliance check over settings exported from devices:

```python
import math, secrets, string

baseline = {  # setting: (expected, description)
    "BitLockerOSDrive": ("On", "OS drive encrypted"),
    "BitLockerRecoveryKeyEscrowed": (True, "recovery key stored in directory"),
    "LocalAdminsCount": (lambda v: v <= 1, "only the managed admin account in local Administrators"),
    "LAPSEnabled": (True, "unique rotated local admin password"),
    "SMB1": ("Disabled", "SMBv1 disabled"),
    "FirewallAllProfiles": (True, "firewall on for domain, private and public"),
    "OfficeMacrosFromInternet": ("Blocked", "macros from the internet blocked"),
    "CredentialGuard": (True, "Credential Guard running"),
}
devices = {
    "PC-0141": {"BitLockerOSDrive": "On", "BitLockerRecoveryKeyEscrowed": True, "LocalAdminsCount": 1, "LAPSEnabled": True,
                "SMB1": "Disabled", "FirewallAllProfiles": True, "OfficeMacrosFromInternet": "Blocked", "CredentialGuard": True},
    "PC-0207": {"BitLockerOSDrive": "On", "BitLockerRecoveryKeyEscrowed": False, "LocalAdminsCount": 3, "LAPSEnabled": False,
                "SMB1": "Enabled", "FirewallAllProfiles": True, "OfficeMacrosFromInternet": "Blocked", "CredentialGuard": False},
}
for name, cfg in devices.items():
    failed = [desc for key, (exp, desc) in baseline.items() if not (exp(cfg[key]) if callable(exp) else cfg[key] == exp)]
    score = 1 - len(failed) / len(baseline)
    print(f"{name}: {score:.0%} of baseline" + ("".join(f"\n   FAIL {f}" for f in failed) if failed else ""))

# What LAPS does conceptually: a long random password per device, rotated and stored securely (never reused)
alphabet = string.ascii_letters + string.digits + "!@#%^*-_=+"
for pc in ["PC-0141", "PC-0207"]:
    pw = "".join(secrets.choice(alphabet) for _ in range(20))
    print(f"{pc}: new local admin password generated ({len(pw)} chars, entropy ≈ {20 * math.log2(len(alphabet)):.0f} bits)")
```

```text
PC-0141: 100% of baseline
PC-0207: 38% of baseline
   FAIL recovery key stored in directory
   FAIL only the managed admin account in local Administrators
   FAIL unique rotated local admin password
   FAIL SMBv1 disabled
   FAIL Credential Guard running
PC-0141: new local admin password generated (20 chars, entropy ≈ 123 bits)
PC-0207: new local admin password generated (20 chars, entropy ≈ 123 bits)
```

PC-0207 shows the classic risky combination: extra local admins, no LAPS, an unescrowed recovery key (so a forgotten PIN or a BitLocker recovery prompt means lost data), SMBv1 still enabled and no Credential Guard. In practice, the real LAPS feature generates, rotates and stores the password itself; you never generate or print these passwords in scripts.

## Encryption in practice

- **BitLocker** with TPM (and optionally a PIN for high-risk devices), silent enablement through MDM, XTS-AES 256, and recovery keys escrowed to Entra ID/AD; rotate recovery keys after use.
- **FileVault** enabled by MDM with the personal recovery key escrowed to the MDM.
- **Service desk process** for recovery keys with identity verification (lesson prerequisites: social engineering).
- **Report** encryption status in compliance (lesson 4.3).

## Local admin rights

Removing admin rights stops a large share of malware and misconfiguration. Handle the exceptions: developers and engineers with tools that need elevation get **just-in-time elevation** (Endpoint Privilege Management, macOS tools like Privileges with logging), self-service app installs via the company portal, and a documented approval process. Track who has rights and review regularly.

## Common mistakes

- **Encryption without escrowed recovery keys.**
- **The same local admin password everywhere** (often set in an image years ago).
- **Admin rights "temporarily"** that become permanent.
- **Baselines applied without testing**, breaking apps and then rolled back entirely.
- **Hardening only new devices** and leaving the existing fleet.

## Try it

An audit finds 300 PCs with a shared local administrator password set in a 2019 image, and 45 users with local admin rights. Plan the fix.

Possible answer: deploy Windows LAPS policy (backing up passwords to Entra ID or AD) to all devices in rings, which rotates the shared password to unique ones; then disable or rename the old built-in account if unused; check for lateral movement indicators since the password may be known. For 45 admins: review each with their manager, remove rights by default, provide managed elevation and company portal apps for real needs, and enforce with a policy that controls local Administrators group membership; report monthly.

## Summary

- High-value hardening: full-disk encryption with escrowed keys, no standing admin rights, unique rotated local admin passwords (LAPS), secure boot and credential protection, attack surface reduction, firewalls and removal of legacy protocols.
- Use benchmarks (CIS, vendor baselines) with automated checks, and document deviations.
- Provide managed elevation instead of admin rights, and harden the existing fleet, not just new devices.

## Key terms

- **Hardening:** Reducing a system's attack surface through configuration.
- **BitLocker / FileVault:** Full-disk encryption for Windows / macOS.
- **Recovery key escrow:** Storing encryption recovery keys centrally.
- **LAPS:** Local Administrator Password Solution, unique rotated admin passwords.
- **Attack surface reduction:** Blocking common attacker techniques.
- **Just-in-time elevation:** Temporary, approved admin rights.
