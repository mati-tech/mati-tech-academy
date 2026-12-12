---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Plan a complete Windows and Active Directory environment
  - Show the course outcomes in a final quiz
skills: [windows-server-administration, active-directory, group-policy, powershell-administration, security-principles]
sources:
  - title: "Microsoft Learn: Windows Server documentation"
    url: https://learn.microsoft.com/en-us/windows-server/
  - title: "Microsoft Learn: Best practices for securing Active Directory"
    url: https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/best-practices-for-securing-active-directory
---

## You've reached the end

You started by installing a server in a lab. Now you can build and run a Windows domain: domain controllers, DNS and DHCP, users and groups, Group Policy, file services, security, patching, monitoring, backups, a connection to Microsoft Entra ID, and PowerShell automation. This lesson reviews the course; the final quiz checks it, and the capstone puts it into practice.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Foundations | Choose editions and Server Core; build a lab; manage servers remotely; use PowerShell objects and the pipeline |
| 2. Active Directory | Explain forests, domains, DCs, DNS, FSMO; build and verify a domain; manage users, groups (AGDLP) and OUs; delegate |
| 3. Policy and services | Create, link, filter and troubleshoot GPOs; run DNS and DHCP with failover; set share and NTFS permissions, DFS and quotas |
| 4. Security | Apply tiering, LAPS, gMSAs and Protected Users; set password policies and PSOs; patch in rings; apply baselines and Defender |
| 5. Operations | Use event logs and monitoring; troubleshoot sign-in, replication and DNS; back up and restore AD; set up hybrid identity |
| 6. Automation | Write safe bulk scripts and modules; run JML processes, tickets and changes; document the environment |

## One environment, all together

A school network with two sites:

```text
corp.mati-tech.info (one forest, one domain)
Sites: Kabul (10.0.0.0/24), Herat (10.0.20.0/24)
DC01, DC02 (Kabul) and DC03 (Herat): AD DS, DNS, DHCP with failover; DC01 holds FSMO roles
SRV01: file server (DFS namespace \\corp.mati-tech.info\Shares), FSRM quotas, shadow copies
OUs: Admin (tier 0) | Corp/Users/{Kabul,Herat} | Corp/Computers/{Laptops,Desktops} | Corp/Servers | Corp/Groups | Disabled
GPOs: WS - Baseline, WS - LAPS, WS - Screen lock, U - Drive maps, SRV - Baseline, DC - Audit policy
Security: tiered admin accounts, Protected Users, Windows LAPS, gMSAs for services, PingCastle quarterly
Operations: patch rings, WEF to a log server, nightly system-state backups plus offline copy, AD Recycle Bin
Cloud: Entra Cloud Sync with password hash sync, MFA via Conditional Access, cloud-only admins
Automation: StaffAdmin PowerShell module in Git for joiners, movers, leavers and weekly reports
```

Check you can explain why each choice was made, and what you'd check first if Herat users couldn't sign in.

## Where to go next

- **Managing devices and endpoints** (Intune, Autopilot, mobile devices).
- **Help desk practice and ITSM**, **Identity and access management**, **Security operations and incident response**.
- **Cloud fundamentals** and Azure administration.
- Certifications such as Microsoft's role-based exams for Windows Server hybrid administration, if useful for your career.

## Common mistakes to avoid from now on

- Domain Admin accounts used for everyday work or on workstations.
- Clients using public DNS servers; a single DC.
- Permissions on individual users; GPOs linked where their objects aren't.
- Untested backups and unpatched systems; changes without rollback plans.

## Try it

Draw your own organisation's (or an imaginary school's) AD design on one page: sites, DCs and roles, OUs, key groups, GPOs, admin tiers, and backup approach. Compare it with the example above.

## Summary

- Windows Server provides roles; Active Directory provides identity; DNS makes it work; Group Policy configures it.
- Security comes from tiering, least privilege, LAPS, gMSAs, strong authentication, patching and monitoring.
- Operations need logs, a method, tested backups and documentation; PowerShell makes it consistent.

## Key terms

- **Hybrid environment:** On-premises AD connected to cloud identity and services.
- **Least privilege:** Giving each account only the access it needs.
