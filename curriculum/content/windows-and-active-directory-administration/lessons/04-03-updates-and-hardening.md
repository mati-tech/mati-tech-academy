---
title: Updates and hardening
module: 4
position: 3
minutes: 30
objectives:
  - Plan monthly patching with test rings and maintenance windows
  - Compare Windows Update for Business, WSUS and Azure Update Manager
  - Apply Microsoft security baselines and Defender protections
  - Reduce attack surface on servers and clients
skills: [windows-server-administration, security-principles]
sources:
  - title: "Microsoft Learn: Windows Update for Business"
    url: https://learn.microsoft.com/en-us/windows/deployment/update/waas-manage-updates-wufb
  - title: "Microsoft Learn: Security Compliance Toolkit and baselines"
    url: https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/security-compliance-toolkit-10
  - title: "Microsoft Learn: Attack surface reduction rules"
    url: https://learn.microsoft.com/en-us/defender-endpoint/attack-surface-reduction
---

## Why this matters

Many breaches use vulnerabilities that had a patch for months. Microsoft releases security updates on the second Tuesday of every month ("Patch Tuesday"); attackers start reverse-engineering them the same day. A reliable patch process, plus secure configuration, removes most easy wins for attackers.

## A patching process

1. **Inventory:** know every server and client and its OS version (AD, Intune, or a simple report).
2. **Rings:** apply updates in stages:
   - **Ring 0 (test):** IT's own machines and test servers, day 1–2.
   - **Ring 1 (pilot):** a few representative users and less critical servers, by day 5–7.
   - **Ring 2 (broad):** everyone else, by day 14.
   - Critical, actively exploited vulnerabilities: faster.
3. **Maintenance windows** for servers, agreed with service owners; restart in a sensible order (application servers before database servers, one DC at a time).
4. **Verify:** report compliance; chase machines that failed or are offline.
5. **Exceptions** are documented with an end date and compensating controls.

## Tools

| Tool | Notes |
| --- | --- |
| **Windows Update for Business** (Group Policy or Intune) | Clients download from Microsoft; you set deferrals, deadlines and rings. Good for laptops that are often outside the office. |
| **WSUS** | On-premises server that downloads, approves and distributes updates; saves bandwidth on slow links; full control. Deprecated by Microsoft (no new features) but still supported and widely used. |
| **Azure Update Manager** (with Azure Arc for on-premises servers) | Cloud-managed schedules and reporting for Windows and Linux servers. |
| **Configuration Manager / Intune** | Full device management in larger organisations. |

Group Policy for Windows Update for Business: Computer Configuration → Administrative Templates → Windows Components → Windows Update → Manage updates offered from Windows Update (deferral days) and Manage end user experience (deadlines and restart behaviour).

```powershell
Get-HotFix | Sort-Object InstalledOn -Descending | Select-Object -First 5      # recent updates
Get-ComputerInfo | Select-Object OsName, OsVersion, OsBuildNumber
```

Also patch **everything else**: firmware and BIOS, hypervisors, browsers, Office, PDF readers, Java, and third-party server software. Windows Server 2025 also supports **hotpatching** (fewer restarts) on Azure Edition and Azure Arc-connected servers with a subscription.

## Security baselines

Microsoft publishes **security baselines** (recommended GPO settings) for Windows 11, Windows Server, Edge and Microsoft 365 Apps in the **Security Compliance Toolkit**. Import them as GPOs, test on a pilot OU, adjust what breaks, then roll out.

```powershell
# from the extracted baseline folder; GPO names vary by baseline version (see its GPOs folder)
Import-GPO -BackupGpoName "MSFT Windows Server 2025 - Member Server" -TargetName "SRV - Baseline" -Path ".\GPOs" -CreateIfNeeded
```

CIS Benchmarks are an alternative. **Policy Analyzer** in the toolkit compares GPOs with a baseline.

## Microsoft Defender

Built into Windows and Windows Server:

- **Microsoft Defender Antivirus** with cloud protection and tamper protection.
- **Attack Surface Reduction (ASR) rules**: block Office apps creating child processes, block credential stealing from LSASS, block executable content from email. Start in **audit mode**, review events, then **block**.
- **Controlled folder access** against ransomware on clients.
- **Windows Defender Firewall** on all profiles, configured by GPO, allowing only needed inbound traffic.
- **Credential Guard** (on by default on many Windows 11 Enterprise devices) protects secrets in memory.
- **Defender for Endpoint/Business** (licensed) adds detection and response across devices.

```powershell
Get-MpComputerStatus | Select-Object AMRunningMode, RealTimeProtectionEnabled, AntivirusSignatureLastUpdated
Set-MpPreference -AttackSurfaceReductionRules_Ids 9e6c4e1f-7d60-472f-ba1a-a39ef669e4b2 -AttackSurfaceReductionRules_Actions AuditMode   # block credential stealing from LSASS, audit first
```

## Reducing attack surface

- Server Core where possible; remove unused roles, features and software.
- Disable SMBv1, old TLS versions (1.0/1.1), and services you don't use.
- Users without local admin rights; application control (**App Control for Business** or **AppLocker**) for high-risk systems.
- **BitLocker** on laptops (and servers in insecure locations), with recovery keys stored in AD or Entra ID.
- PowerShell **script block logging** and transcription for investigation.

## Common mistakes

- **Patching only Windows**, not firmware, browsers and applications.
- **Approving all updates to all servers at once** without a test ring.
- **Turning on ASR rules in block mode everywhere** without auditing first.
- **Leaving machines that "can't be patched"** without isolation or a plan.

## Try it

1. Design a patch schedule for a company with 300 laptops, 20 servers and 2 domain controllers.
2. An application stops working after a baseline GPO is applied. How do you handle it?

Possible answers: 1. Patch Tuesday: ring 0 (IT laptops, test servers) on day 1; ring 1 (30 pilot users, non-critical servers, DC02) around day 3–5; ring 2 (all laptops via Windows Update for Business deadlines, remaining servers, then DC01) by day 14, with server windows on weekend evenings and DCs restarted one at a time; weekly compliance report; emergency process for exploited vulnerabilities. 2. Use Policy Analyzer or `gpresult` to identify the setting that breaks it (test removing settings on a pilot machine), create a targeted exception (a separate GPO for the affected computers, documented with risk, owner and review date), and ask the vendor for a fix.

## Summary

- Patch monthly in rings with maintenance windows, compliance reporting and documented exceptions; patch firmware and applications too.
- Use Windows Update for Business, WSUS, Azure Update Manager or Intune/ConfigMgr to control rollout.
- Apply Microsoft or CIS baselines via GPO after testing; enable Defender, ASR rules (audit first), firewall, BitLocker and logging.
- Remove what you don't need.

## Key terms

- **Patch Tuesday:** Microsoft's monthly security update release, the second Tuesday.
- **Update ring:** A group of devices receiving updates at a particular stage.
- **WSUS:** Windows Server Update Services, an on-premises update server.
- **Security baseline:** A recommended set of security settings.
- **ASR rules:** Defender rules that block common attack behaviours.
- **BitLocker:** Full-disk encryption for Windows.
