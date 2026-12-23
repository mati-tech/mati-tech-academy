---
title: Drivers, firmware and feature upgrades
module: 3
position: 3
minutes: 30
objectives:
  - Manage driver and firmware updates
  - Plan Windows feature upgrades
  - Test hardware and app compatibility
skills: [patch-application-management]
sources:
  - title: "Microsoft Learn: Windows 11 requirements"
    url: https://learn.microsoft.com/en-us/windows/whats-new/windows-11-requirements
  - title: "Microsoft Learn: Windows 10 end of support"
    url: https://learn.microsoft.com/en-us/lifecycle/products/windows-10-home-and-pro
  - title: "Microsoft Learn: Driver and firmware updates for Windows in Intune"
    url: https://learn.microsoft.com/en-us/mem/intune/protect/windows-driver-updates-overview
---

## Why this matters

Security updates aren't the whole story. **Firmware** (BIOS/UEFI, Thunderbolt, SSD, Intel ME) has vulnerabilities too, and some attacks (like those on Secure Boot) live below the operating system. **Drivers** cause crashes, battery drain and docking problems. And whole **operating system versions** reach end of support: Windows 10 support ended on 14 October 2025 (with paid Extended Security Updates available for a limited time), so organisations had to move their fleets to Windows 11. Managing these carefully avoids both security gaps and broken devices.

## Drivers and firmware

- **Sources**: Windows Update (driver and firmware updates published by manufacturers), OEM tools (Dell Command Update, HP Image Assistant, Lenovo System Update/Commercial Vantage), and OEM catalogues used by Configuration Manager or other tools.
- **Control**: Intune driver update policies let you review and approve drivers per hardware model, automatically or manually, using the same rings as other updates.
- **Firmware specifics**: updates may suspend BitLocker for one restart (the tool should handle this), need AC power, and can't always be rolled back; pilot on each model.
- **Standardise models** to keep the matrix of drivers manageable; track BIOS versions in inventory.

## Feature upgrades

A **feature update** (for example Windows 11 24H2 → 25H2) or a **platform upgrade** (Windows 10 → 11, a new macOS major version) is a bigger change than a monthly patch: new features, changed behaviour, sometimes removed features, and new hardware requirements. Each Windows version has a support lifetime (24 months for Pro and 36 months for Enterprise/Education H2 releases), so upgrades are a recurring project, not a one-off.

## Readiness assessment

Before upgrading, check every device against the requirements and known blockers. Windows 11 requires, among other things, a supported 64-bit CPU, 4 GB RAM, 64 GB storage, UEFI with Secure Boot capability, and **TPM 2.0**:

```python
import pandas as pd

devices = pd.DataFrame([
    {"name": "PC-001", "model": "EliteBook 840 G8", "cpu_supported": True, "tpm": "2.0", "ram_gb": 16, "disk_free_gb": 120, "uefi": True, "apps": ["office", "1c"]},
    {"name": "PC-002", "model": "EliteBook 840 G3", "cpu_supported": False, "tpm": "2.0", "ram_gb": 8, "disk_free_gb": 60, "uefi": True, "apps": ["office"]},
    {"name": "PC-003", "model": "OptiPlex 7090", "cpu_supported": True, "tpm": "2.0", "ram_gb": 8, "disk_free_gb": 12, "uefi": True, "apps": ["office", "cad-2019"]},
    {"name": "PC-004", "model": "ThinkPad T14 G2", "cpu_supported": True, "tpm": "2.0", "ram_gb": 16, "disk_free_gb": 200, "uefi": True, "apps": ["office", "scanner-old"]},
    {"name": "PC-005", "model": "OptiPlex 7040", "cpu_supported": False, "tpm": "1.2", "ram_gb": 4, "disk_free_gb": 80, "uefi": False, "apps": ["office"]},
    {"name": "PC-006", "model": "ThinkPad T14 G2", "cpu_supported": True, "tpm": "none", "ram_gb": 16, "disk_free_gb": 150, "uefi": True, "apps": ["office"]},
])
app_blockers = {"cad-2019": "vendor supports Windows 11 only from CAD 2022", "scanner-old": "no Windows 11 driver for the scanner"}

def assess(d):
    hard, fixable = [], []
    if not d.cpu_supported: hard.append("CPU not supported")
    if d.tpm == "1.2": hard.append("TPM 1.2 only")
    if d.tpm == "none": fixable.append("TPM disabled in firmware? enable fTPM/PTT")
    if d.ram_gb < 4: hard.append("RAM < 4 GB")
    if not d.uefi: fixable.append("legacy BIOS mode: convert disk to GPT (MBR2GPT) and switch to UEFI")
    if d.disk_free_gb < 25: fixable.append("free disk space for the upgrade")
    fixable += [f"app: {app_blockers[a]}" for a in d.apps if a in app_blockers]
    status = "replace hardware" if hard else ("fix, then upgrade" if fixable else "ready")
    return status, "; ".join(hard + fixable) or "-"

devices[["status", "reasons"]] = devices.apply(lambda d: pd.Series(assess(d)), axis=1)
for d in devices.itertuples():
    print(f"{d.name}  {d.model:17} {d.status:18} {d.reasons}")
print()
print(devices["status"].value_counts().to_string())
```

```text
PC-001  EliteBook 840 G8  ready              -
PC-002  EliteBook 840 G3  replace hardware   CPU not supported
PC-003  OptiPlex 7090     fix, then upgrade  free disk space for the upgrade; app: vendor supports Windows 11 only from CAD 2022
PC-004  ThinkPad T14 G2   fix, then upgrade  app: no Windows 11 driver for the scanner
PC-005  OptiPlex 7040     replace hardware   CPU not supported; TPM 1.2 only; legacy BIOS mode: convert disk to GPT (MBR2GPT) and switch to UEFI
PC-006  ThinkPad T14 G2   fix, then upgrade  TPM disabled in firmware? enable fTPM/PTT

status
fix, then upgrade    3
replace hardware     2
ready                1
```

Many devices showing "no TPM" actually have a firmware TPM (Intel PTT, AMD fTPM) that is simply disabled, which can often be switched on remotely with OEM tools. Hardware that can't run the new OS goes into the **replacement plan** and budget; app blockers go to application owners with deadlines.

## Running the upgrade

1. **Inventory and readiness** (above), using tools such as Intune's Windows 11 readiness report or Endpoint analytics.
2. **App testing**: business-critical apps tested by their owners; use pilot users in each department.
3. **Rings**: pilot → early → broad, with feature update policies that target a specific version.
4. **Communication**: what changes for users, when, how long the upgrade takes (typically 30–90 minutes with restarts), where to get help.
5. **Monitor**: success rate, rollback rate, post-upgrade tickets and crashes (Endpoint analytics, Windows Update reports).
6. **Rollback window**: Windows keeps the previous version for 10 days by default; extend it during pilots if needed.

## Common mistakes

- **Leaving the upgrade too late** and paying for extended support or running unsupported systems.
- **Ignoring firmware** because "it's hardware".
- **Approving all drivers automatically** for every model without pilots.
- **Skipping app owners** in testing.
- **Treating "no TPM" as "replace"** without checking firmware settings.

## Try it

You have 900 Windows 10 devices left with six months of paid extended updates remaining. Readiness shows 600 ready, 180 fixable and 120 needing replacement. Plan the next six months.

Possible answer: month 1: pilot Windows 11 on 50 ready devices across departments, fix app blockers and enable TPM/UEFI on fixable devices with OEM tools; months 2–3: upgrade the remaining ready devices in rings; months 2–4: work through fixable devices; months 1–5: procure and deploy 120 replacements via Autopilot, prioritising devices with sensitive data; month 6: chase stragglers, report weekly; isolate or decommission any device left unsupported when extended updates end.

## Summary

- Drivers and firmware need managed, piloted updates per model; standardise hardware and track firmware versions.
- Feature and platform upgrades are recurring projects driven by support lifetimes; Windows 10 support ended in October 2025.
- Assess readiness (CPU, TPM, UEFI, RAM, disk, apps), fix what's fixable, replace what isn't, and upgrade in rings with communication and monitoring.

## Key terms

- **Firmware:** Low-level software in hardware components (BIOS/UEFI, controllers).
- **Feature update:** A new version of the operating system.
- **TPM:** Trusted Platform Module, a security chip (or firmware equivalent).
- **Readiness assessment:** Checking devices against upgrade requirements.
- **End of support:** The date after which a product gets no more security updates.
