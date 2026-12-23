---
title: Windows management with PowerShell
module: 2
position: 2
minutes: 35
objectives:
  - Query and change device settings with PowerShell
  - Write safe remediation scripts
  - Use proactive remediations
skills: [endpoint-provisioning-configuration]
sources:
  - title: "Microsoft Learn: PowerShell documentation"
    url: https://learn.microsoft.com/en-us/powershell/
  - title: "Microsoft Learn: Remediations in Intune"
    url: https://learn.microsoft.com/en-us/mem/intune/fundamentals/remediations
  - title: "Microsoft Learn: Use PowerShell scripts on Windows devices in Intune"
    url: https://learn.microsoft.com/en-us/mem/intune/apps/intune-management-extension
---

## Why this matters

Policies cover most settings, but there's always something they can't do: fix a broken service, clean a full disk, read a value from an old app's config file, or check something no CSP exposes. **PowerShell** is the Windows administrator's tool for these gaps, run locally, remotely or through the endpoint management tool on thousands of devices. Scripts at that scale must be safe, idempotent and observable.

## Querying a device

PowerShell works with **objects**, not text, so you can filter and select properties:

```powershell
# OS and hardware
Get-CimInstance Win32_OperatingSystem | Select-Object Caption, Version, BuildNumber, LastBootUpTime
Get-CimInstance Win32_BIOS | Select-Object SerialNumber, SMBIOSBIOSVersion

# Disk space on the system drive, in GB
Get-Volume -DriveLetter C | Select-Object @{n='FreeGB';e={[math]::Round($_.SizeRemaining/1GB,1)}}, @{n='SizeGB';e={[math]::Round($_.Size/1GB,1)}}

# BitLocker status, installed updates, a service, and a registry value
Get-BitLockerVolume -MountPoint C: | Select-Object VolumeStatus, ProtectionStatus, EncryptionPercentage
Get-HotFix | Sort-Object InstalledOn -Descending | Select-Object -First 5 HotFixID, InstalledOn
Get-Service -Name Spooler | Select-Object Status, StartType
Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion' | Select-Object DisplayVersion, CurrentBuild
```

Remotely, use **PowerShell remoting** (`Invoke-Command -ComputerName PC01 -ScriptBlock {...}`) over WinRM inside the network, or run scripts through Intune, Configuration Manager or other tools for devices anywhere.

## Detection and remediation

Intune **Remediations** (and similar features in other tools) run a pair of scripts on a schedule:

- A **detection script** checks a condition and exits with **0** (compliant, do nothing) or **1** (issue found).
- A **remediation script** runs only when detection exits 1, and fixes the issue.
- Output written to standard output appears in the console, so you can see results across the fleet.

Example: make sure the temp folder doesn't fill the disk.

```powershell
# Detect-TempSize.ps1
$limitGB = 5
$path = "$env:windir\Temp"
$sizeGB = (Get-ChildItem $path -Recurse -Force -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum / 1GB
if ($sizeGB -gt $limitGB) { Write-Output ("Temp is {0:N1} GB" -f $sizeGB); exit 1 }
Write-Output ("Temp OK: {0:N1} GB" -f $sizeGB); exit 0
```

```powershell
# Remediate-TempSize.ps1
$path = "$env:windir\Temp"
$cutoff = (Get-Date).AddDays(-7)                       # only files older than 7 days
$removed = 0
Get-ChildItem $path -Recurse -Force -File -ErrorAction SilentlyContinue |
  Where-Object LastWriteTime -lt $cutoff |
  ForEach-Object { try { Remove-Item $_.FullName -Force -ErrorAction Stop; $removed++ } catch { } }   # skip files in use
Write-Output "Removed $removed old temp files"
exit 0
```

These scripts aren't run in this course environment (it has no Windows); try them in a Windows VM before assigning them anywhere.

## Writing safe fleet scripts

- **Idempotent**: running twice does no harm (check before changing).
- **Narrow**: delete only what you mean to (age filters, specific paths, never wildcards on user folders).
- **Fail safely**: catch errors, don't stop halfway in a broken state; use `-WhatIf` while testing.
- **Context**: know whether the script runs as **SYSTEM** or as the user (different registry hives, drives and permissions); 64-bit vs 32-bit PowerShell matters for registry paths.
- **Logging**: short, structured output for the console; detailed logs to a local file if needed.
- **Signing**: sign scripts with a code-signing certificate and use an execution policy that requires signatures where possible.
- **No secrets** in scripts (they're readable on devices and in the console); use managed identities, certificates or the management tool's secure features.
- **Test → pilot → broad**, as with any change.

## Other PowerShell uses

- **Microsoft Graph PowerShell SDK** for managing Intune and Entra ID objects (lesson 5.2).
- **Desired State Configuration** and tools like Ansible (with WinRM or SSH) for configuration as code.
- **Bulk operations** in AD (lesson prerequisites) and reporting.

## Common mistakes

- **Scripts that delete too much** (a wrong variable becoming an empty path).
- **Assuming user context** when running as SYSTEM, or the reverse.
- **No exit codes**, so the console can't tell success from failure.
- **Hard-coded passwords** in scripts.
- **Deploying to all devices** straight from the author's laptop.

## Try it

Users report Outlook search breaks when the Windows Search service is stopped. Write the logic for a detection/remediation pair.

Possible answer: detection: `Get-Service WSearch`; if `Status -ne 'Running'` or `StartType -ne 'Automatic'`, output the state and exit 1, else exit 0. Remediation: `Set-Service WSearch -StartupType Automatic; Start-Service WSearch`, wrapped in try/catch, output the result, exit 0 on success and 1 on failure. Run as SYSTEM, schedule hourly, pilot on 20 devices, then check how many devices needed remediation (a high number suggests a root cause such as a conflicting policy or app).

## Summary

- PowerShell queries and changes Windows devices through objects (CIM, cmdlets, registry), locally, remotely or via management tools.
- Detection/remediation pairs use exit codes 0/1 and output for fleet visibility.
- Fleet scripts must be idempotent, narrow, safe on failure, aware of SYSTEM vs user context, logged, signed, secret-free and piloted.

## Key terms

- **CIM/WMI:** Windows management instrumentation interfaces for system information.
- **PowerShell remoting:** Running commands on remote computers over WinRM or SSH.
- **Detection script:** A script that checks for an issue and returns an exit code.
- **Remediation script:** A script that fixes the detected issue.
- **Idempotent:** Safe to run repeatedly with the same result.
- **SYSTEM context:** Running with the local system account's privileges.
