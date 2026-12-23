---
title: Application deployment
module: 3
position: 1
minutes: 35
objectives:
  - Package and deploy applications
  - Use required and available assignments
  - Handle dependencies, supersedence and removal
skills: [patch-application-management]
sources:
  - title: "Microsoft Learn: Win32 app management in Intune"
    url: https://learn.microsoft.com/en-us/mem/intune/apps/apps-win32-app-management
  - title: "Microsoft Learn: Windows Package Manager (winget)"
    url: https://learn.microsoft.com/en-us/windows/package-manager/
  - title: "Microsoft Learn: MSIX overview"
    url: https://learn.microsoft.com/en-us/windows/msix/overview
---

## Why this matters

People need applications to work, and every application is also software to patch and licences to count. Installing apps by hand creates unknown versions, unlicensed copies and admin rights handed out "just to install something". Centralised deployment gives users the apps they need quickly while IT knows exactly what's installed where.

## Package formats

| Platform | Formats | Notes |
|---|---|---|
| Windows | **MSI**, **MSIX**, EXE installers, Microsoft Store apps, **winget** packages | MSI supports silent install and clean uninstall; EXE installers need vendor-specific silent switches; MSIX is containerised with clean removal |
| macOS | .pkg, .dmg, App Store (VPP) | .pkg installs silently; VPP licences assigned via Apple Business Manager |
| Linux | .deb, .rpm, Snap, Flatpak | From repositories managed by IT |
| Mobile | App stores, managed Google Play, Apple VPP, in-house signed apps | Managed apps can receive app configuration and protection |

In Intune, desktop apps are wrapped as **.intunewin** packages with an install command, uninstall command, requirements (OS version, architecture, disk space) and a **detection rule** (file version, registry key, MSI product code or a script) that tells the tool whether the app is installed.

## A deployment specification

For each app, write down (and keep in version control) what the packager needs:

```yaml
# app spec: 7-Zip
name: 7-Zip
version: "24.09"
vendor: Igor Pavlov
licence: free (LGPL)
installer: 7z2409-x64.msi
install: msiexec /i "7z2409-x64.msi" /qn /norestart
uninstall: msiexec /x {23170F69-40C1-2702-2409-000001000000} /qn /norestart
detection:
  type: file_version
  path: C:\Program Files\7-Zip\7z.exe
  operator: ">="
  version: "24.09"
requirements: { os: "Windows 10 22H2+", arch: x64, disk_mb: 20 }
supersedes: "7-Zip 23.01 (uninstall previous)"
assignment:
  required: [grp-devices-all-windows]
  available: []
pilot: grp-it-pilot
owner: endpoint-team
```

Detection must match what the installer actually produces; a wrong rule makes the tool reinstall the app forever or report failure for a working install. **Test** install, detection, upgrade and uninstall on a clean VM before assigning.

## Assignment types

- **Required**: installs automatically on targeted devices or users (security tools, VPN, core productivity).
- **Available**: shown in the **company portal** (self-service app store) for users to install when they need it; reduces tickets and keeps rarely used apps off most devices.
- **Uninstall**: removes the app (when retiring software or licences).
- Target devices for machine-wide software, users for software that follows the person; licence-limited apps can require approval.

## Dependencies and supersedence

- **Dependencies**: install the runtime first (Visual C++ redistributable, .NET, Java).
- **Supersedence**: a new version replaces the old one, either upgrading in place or uninstalling the old first; avoid leaving two versions.
- **Updates for third-party apps**: browsers and many apps update themselves; others need repackaging for each version, or tools that automate it (winget-based solutions, Patch My PC, Configuration Manager third-party updates, Jamf App Installers).

## Least privilege for installs

Users shouldn't need local admin rights to get software. The company portal installs as SYSTEM; **Endpoint Privilege Management** or similar tools allow elevation for specific approved apps; developers get managed elevation rules rather than permanent admin (lesson 4.1).

## Common mistakes

- **Wrong detection rules**, causing reinstall loops.
- **EXE installers deployed without silent switches**, hanging on a hidden prompt.
- **Everything required** for everyone, bloating devices.
- **No uninstall command**, making retirement impossible.
- **Giving users admin rights** so they can install apps themselves.

## Try it

The finance team needs a tax reporting application (EXE installer from a Russian vendor, updated every quarter) on 25 PCs. Plan the deployment.

Possible answer: find the installer's silent switches (vendor documentation or `/?`), or repackage to MSI/MSIX if needed; write the app spec with install/uninstall commands, a detection rule on the main executable's file version, and requirements; test on a clean VM including upgrade from the previous version; deploy as required to a finance device group with an IT pilot first; for quarterly updates, create a new version that supersedes the old one, test, then assign; track licences; publish a knowledge article for the service desk.

## Summary

- Package apps in silent-installable formats (MSI, MSIX, .intunewin, .pkg, managed store apps) with install, uninstall, requirements and accurate detection rules.
- Use required assignments for essentials and available (self-service) for the rest; handle dependencies and supersedence; automate third-party updates.
- Test install, detection, upgrade and removal, and avoid giving users admin rights to install software.

## Key terms

- **Silent install:** Installation without user prompts.
- **Detection rule:** How the management tool decides an app is installed.
- **Required / available assignment:** Automatic install / self-service install.
- **Company portal:** The self-service app catalogue for users.
- **Supersedence:** A new app version replacing an old one.
- **MSIX:** A modern containerised Windows package format.
