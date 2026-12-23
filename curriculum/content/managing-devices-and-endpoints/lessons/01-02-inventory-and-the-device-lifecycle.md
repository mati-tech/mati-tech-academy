---
title: Inventory and the device lifecycle
module: 1
position: 2
minutes: 30
objectives:
  - Build and reconcile a device inventory
  - Track the lifecycle from purchase to disposal
  - Use inventory data for decisions
skills: [endpoint-provisioning-configuration]
sources:
  - title: "CIS Critical Security Controls v8: Control 1, inventory of enterprise assets"
    url: https://www.cisecurity.org/controls/inventory-and-control-of-enterprise-assets
  - title: "ITIL 4: IT asset management practice (overview)"
    url: https://en.wikipedia.org/wiki/IT_asset_management
  - title: "Microsoft Learn: Intune device inventory"
    url: https://learn.microsoft.com/en-us/mem/intune/remote-actions/device-inventory
---

## Why this matters

You can't secure, patch or support a device you don't know exists. **Inventory of enterprise assets** is the first of the CIS Critical Security Controls for a reason. Inventory also answers money questions (how many laptops are due for replacement next year?) and audit questions (where is laptop SN 5CG1234XYZ, who has it, and is it encrypted?).

## Sources of truth

No single system knows everything; each sees a different slice:

| Source | Knows |
|---|---|
| Purchasing / asset register | Serial, model, cost, purchase date, warranty, owner department |
| MDM / UEM | Enrolled devices, OS version, compliance, encryption, last check-in, primary user |
| Directory (AD / Entra ID) | Computer objects, joins, last logon |
| EDR / antivirus console | Devices with the agent, health, last seen |
| Network (DHCP, NAC, Wi-Fi) | Devices actually connecting |
| Service desk / CMDB | Assignments, repairs, incidents |

**Reconciliation** compares them by a stable key (serial number is best; hostnames change) and turns differences into actions:

```python
import pandas as pd

assets = pd.DataFrame({"serial": ["5CG01", "5CG02", "5CG03", "5CG04", "C02X1", "C02X2", "5CG05"],
                       "model": ["EliteBook 840"] * 4 + ["MacBook Air"] * 2 + ["EliteBook 840"],
                       "purchased": pd.to_datetime(["2021-03-01", "2022-05-10", "2023-01-15", "2025-02-01", "2022-09-01", "2024-03-01", "2020-06-01"]),
                       "status": ["in use", "in use", "in use", "in use", "in use", "in use", "disposed"]})
mdm = pd.DataFrame({"serial": ["5CG01", "5CG02", "5CG04", "C02X1", "C02X2", "5CG09"],
                    "user": ["ivanova", "petrov", "sidorov", "kim", "smirnova", "unknown"],
                    "encrypted": [True, True, False, True, True, True],
                    "last_checkin_days": [1, 45, 0, 2, 1, 3]})
edr = pd.DataFrame({"serial": ["5CG01", "5CG02", "5CG03", "5CG04", "C02X1", "5CG09"]})

inv = assets.merge(mdm, on="serial", how="outer", indicator="in_mdm").merge(edr.assign(edr=True), on="serial", how="left")
inv["edr"] = inv["edr"].fillna(False).astype(bool)

findings = []
for r in inv.itertuples():
    if r.in_mdm == "left_only" and r.status == "in use": findings.append((r.serial, "in asset register but not enrolled in MDM"))
    if r.in_mdm == "right_only": findings.append((r.serial, "enrolled in MDM but not in asset register (unknown device)"))
    if r.in_mdm == "both" and r.status == "disposed": findings.append((r.serial, "disposed but still enrolled"))
    if r.in_mdm != "left_only" and not r.edr: findings.append((r.serial, "managed but no EDR agent"))
    if r.encrypted is False: findings.append((r.serial, "not encrypted"))
    if r.last_checkin_days == r.last_checkin_days and r.last_checkin_days > 30: findings.append((r.serial, f"stale: no check-in for {r.last_checkin_days:.0f} days"))
for serial, issue in findings:
    print(f"{serial}: {issue}")

age = (pd.Timestamp("2026-12-23") - assets.loc[assets["status"] == "in use", "purchased"]).dt.days / 365.25
print(f"\nin-use devices older than 4 years (replacement candidates): {(age > 4).sum()} of {len(age)}")
```

```text
5CG02: stale: no check-in for 45 days
5CG03: in asset register but not enrolled in MDM
5CG04: not encrypted
5CG09: enrolled in MDM but not in asset register (unknown device)
C02X2: managed but no EDR agent

in-use devices older than 4 years (replacement candidates): 3 of 6
```

Each finding becomes a task: find and enrol 5CG03, investigate the unknown 5CG09 (a personal device? a gap in the asset register?), install EDR on C02X2, fix encryption on 5CG04, contact petrov about the stale device. Run reconciliation automatically (weekly) and track the number of findings over time.

## The device lifecycle

1. **Plan and procure**: standard models, warranty, leasing or purchase, delivery to IT or directly to users (zero-touch, lesson 1.3).
2. **Provision**: register (Autopilot/ADE), enrol, configure, assign to a user.
3. **Operate**: updates, support, monitoring, reassignment when people change roles.
4. **Repair and replace**: warranty claims, loaners, refresh cycles (typically 3–5 years for laptops).
5. **Retire**: wipe, remove from management and directory, sanitise or destroy storage, recycle or resell with certificates (lesson 6.1).

Record lifecycle **state** and **owner** for every device, and make every transition update the inventory (ideally automatically through the service desk and MDM).

## Using inventory data

- Budget: refresh forecasts by purchase year.
- Security: unencrypted, unmanaged or unprotected devices.
- Licensing: software installations versus licences.
- Standardisation: too many models make support harder.
- Audits: proof of control for ISO 27001, SOC 2, or regulators.

## Common mistakes

- **Hostname as the key** (renamed devices look like new ones).
- **Spreadsheet inventories** updated once a year.
- **Ignoring devices that never enrolled**, which are the most risky.
- **No process for leavers' devices**, which disappear.
- **Inventory without owners**, so findings go nowhere.

## Try it

Your reconciliation shows 40 devices in the asset register that never appear in MDM, EDR or the network. What could they be and what do you do?

Possible answer: devices in storage, lost or stolen devices, devices kept by leavers, devices disposed without updating the register, or register errors. Check storage and loan pools, compare with leaver records and the service desk, contact last known owners, mark confirmed losses (and wipe/report if they ever reconnect), correct the register, and fix the process that let them slip (leaver checklist, disposal workflow updating the register).

## Summary

- Inventory is the foundation for security, budgeting and audits; no single system sees everything.
- Reconcile asset register, MDM, directory, EDR and network data by serial number and turn differences into owned tasks, automatically and regularly.
- Track each device's lifecycle state and owner from procurement to secure disposal.

## Key terms

- **Asset register:** The financial and ownership record of devices.
- **Reconciliation:** Comparing inventory sources to find gaps.
- **Stale device:** A device that hasn't checked in for a long time.
- **Refresh cycle:** The planned interval for replacing devices.
- **Lifecycle state:** A device's current stage (in stock, in use, in repair, retired).
