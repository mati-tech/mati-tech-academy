---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Design endpoint management for an organisation
  - Show the course outcomes in a final quiz
skills: [endpoint-provisioning-configuration, patch-application-management, endpoint-security-compliance]
sources:
  - title: "Microsoft Learn: Microsoft Intune documentation"
    url: https://learn.microsoft.com/en-us/mem/intune/
  - title: "CIS Critical Security Controls"
    url: https://www.cisecurity.org/controls
---

## You've reached the end

You can now run endpoint management for a real organisation: choose MDM, UEM, MAM and co-management approaches; keep a reconciled inventory across the lifecycle; provision devices with zero-touch enrolment; configure them with profiles, baselines and scripts without conflicts; manage macOS, Linux and mobile devices; package and deploy apps; patch in rings with honest compliance metrics; handle drivers, firmware and OS upgrades; harden devices with encryption, LAPS and no standing admin rights; deploy and support EDR; enforce compliance with conditional access; monitor, report and automate safely through APIs; support users remotely; retire and sanitise devices; and operate the service with controlled changes and a protected console. The final quiz checks the ideas; the capstone asks you to build a managed fleet.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Foundations | Explain MDM/UEM/MAM, reconcile inventory, design zero-touch provisioning |
| 2. Configuration | Use profiles, CSPs, GPO and baselines without conflicts; write safe PowerShell remediations; manage macOS, Linux and mobile |
| 3. Applications and updates | Package and deploy apps, run update rings, measure patch compliance, plan OS upgrades |
| 4. Security and compliance | Harden with encryption, LAPS and ASR; support EDR response; enforce compliance with conditional access |
| 5. Automation and support | Report from fleet data, automate through APIs safely, troubleshoot with logs |
| 6. Lifecycle and operations | Retire, wipe and sanitise devices; run controlled, measured endpoint operations |

## Design endpoint management

Before the quiz, sketch endpoint management for a 1,500-person company with offices in Moscow, Kazan and Novosibirsk, 1,200 Windows laptops, 150 Macs, 40 Linux workstations and corporate and personal phones:

- **Tooling**: a UEM for Windows, macOS and mobile (cloud or self-hosted according to regulatory needs), Ansible for Linux, EDR on every platform, inventory reconciliation weekly.
- **Provisioning**: Autopilot and Apple ADE through resellers; Android zero-touch for corporate phones; app protection for personal phones.
- **Configuration**: layered policies (baseline, department, exceptions) with naming and documentation; GPO retired where MDM owns settings.
- **Apps and updates**: company portal for optional apps; four update rings with deadlines; third-party patching automated; Windows feature upgrades planned yearly.
- **Security**: BitLocker/FileVault with escrowed keys, LAPS, no standing admin, ASR rules after audit, compliance policies feeding conditional access with report-only rollout and break-glass accounts.
- **Operations**: RBAC with scope tags per office, multiple admin approval for wipes, change rings for every change, monthly service report, documented lost-device and leaver processes, NIST SP 800-88 disposal with certificates.

## Where to go next

- **Courses here:** Identity and Access Management, Security Operations and Incident Response, Network Services and Troubleshooting, Cloud Security, Shell Scripting and Automation, Infrastructure as Code.
- **Certifications:** Microsoft Endpoint Administrator Associate (MD-102), Jamf Certified Admin, CompTIA Security+.
- **Practice:** get a Microsoft 365 developer or trial tenant, enrol Windows and macOS VMs, and build baselines, rings, compliance and conditional access end to end.

## Key terms

- **UEM:** Unified endpoint management.
- **Zero-touch provisioning:** Enrolment without IT handling devices.
- **Update ring:** A group receiving updates with a set delay.
- **Conditional access:** Access decisions using device and user signals.
- **LAPS:** Unique, rotated local administrator passwords.
