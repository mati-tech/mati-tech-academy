---
title: Automating administration with PowerShell
module: 6
position: 1
minutes: 35
objectives:
  - Write a script that creates users in bulk from a CSV file
  - Make scripts safe with parameters, -WhatIf, validation, error handling and logging
  - Turn scripts into reusable functions and modules
  - Schedule scripts securely with gMSAs and store them in Git
skills: [powershell-administration, active-directory]
sources:
  - title: "Microsoft Learn: about_Functions_Advanced"
    url: https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_functions_advanced
  - title: "Microsoft Learn: about_Try_Catch_Finally"
    url: https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_try_catch_finally
  - title: "Microsoft Learn: Microsoft.PowerShell.SecretManagement"
    url: https://learn.microsoft.com/en-us/powershell/utility-modules/secretmanagement/overview
---

## Why this matters

At the start of the school year 120 new staff arrive; at the end of a project 40 accounts must be disabled; every Monday someone wants a report of inactive accounts. Clicking through consoles takes days and causes mistakes. A tested script does it in minutes, the same way every time, and leaves a log.

## The input

```text
FirstName,LastName,Department,Title,Site,Manager
Sara,Ahmadi,Teaching,Mathematics teacher,Kabul,rahim.karimi
Ahmad,Noori,Teaching,Physics teacher,Herat,
Laila,Hakimi,Finance,Accountant,Kabul,farid.azizi
```

HR exports this; the script turns each row into an account in the right OU with the right groups.

## A safe onboarding script

```powershell
# New-StaffAccounts.ps1
[CmdletBinding(SupportsShouldProcess)]
param(
    [Parameter(Mandatory)]
    [ValidateScript({ Test-Path $_ })]
    [string]$CsvPath,

    [string]$LogPath = "C:\Logs\onboarding-$(Get-Date -Format yyyyMMdd-HHmm).log"
)

#Requires -Modules ActiveDirectory
$ErrorActionPreference = 'Stop'
$domain = 'mati-tech.info'
$ouBySite = @{
    Kabul = 'OU=Kabul,OU=Users,OU=Corp,DC=corp,DC=mati-tech,DC=info'
    Herat = 'OU=Herat,OU=Users,OU=Corp,DC=corp,DC=mati-tech,DC=info'
}
$groupsByDepartment = @{
    Teaching = @('GG-Teachers')
    Finance  = @('GG-Finance-Staff')
}

function Write-Log([string]$Message) {
    $line = "{0:u}  {1}" -f (Get-Date), $Message
    Add-Content -Path $LogPath -Value $line
    Write-Verbose $line
}

function New-InitialPassword {
    $words = 'maize','river','cedar','lamp','orbit','falcon','silk','harbor','stone','meadow'
    $pick = Get-Random -InputObject $words -Count 3
    '{0}-{1}-{2}-{3}' -f $pick[0], $pick[1], $pick[2], (Get-Random -Minimum 10 -Maximum 99)
}

foreach ($row in Import-Csv -Path $CsvPath) {
    try {
        $sam = ("{0}.{1}" -f $row.FirstName, $row.LastName).ToLower() -replace '[^a-z.]', ''
        if (Get-ADUser -Filter "SamAccountName -eq '$sam'") {
            Write-Log "SKIP  $sam already exists"
            continue
        }
        $ou = $ouBySite[$row.Site]
        if (-not $ou) { throw "Unknown site '$($row.Site)'" }

        if ($PSCmdlet.ShouldProcess($sam, "Create user in $ou")) {
            $plain = New-InitialPassword
            $params = @{
                Name                  = "$($row.FirstName) $($row.LastName)"
                GivenName             = $row.FirstName
                Surname               = $row.LastName
                SamAccountName        = $sam
                UserPrincipalName     = "$sam@$domain"
                Department            = $row.Department
                Title                 = $row.Title
                Path                  = $ou
                AccountPassword       = (ConvertTo-SecureString $plain -AsPlainText -Force)
                ChangePasswordAtLogon = $true
                Enabled               = $true
            }
            if ($row.Manager) { $params.Manager = $row.Manager }
            New-ADUser @params

            foreach ($group in $groupsByDepartment[$row.Department]) {
                Add-ADGroupMember -Identity $group -Members $sam
            }
            Write-Log "OK    $sam created in $ou"
            [pscustomobject]@{ User = $sam; InitialPassword = $plain }   # hand over securely, then discard
        }
    }
    catch {
        Write-Log "ERROR $($row.FirstName) $($row.LastName): $($_.Exception.Message)"
        Write-Warning "Failed: $($row.FirstName) $($row.LastName) - $($_.Exception.Message)"
    }
}
```

```powershell
.\New-StaffAccounts.ps1 -CsvPath .\new-staff.csv -WhatIf -Verbose      # dry run: shows what it would do
.\New-StaffAccounts.ps1 -CsvPath .\new-staff.csv | Export-Csv .\handover.csv -NoTypeInformation
```

What makes it safe:

- **`SupportsShouldProcess`** gives the script `-WhatIf` and `-Confirm` for free.
- **Validated parameters** instead of hard-coded paths.
- **`$ErrorActionPreference = 'Stop'`** turns errors into exceptions that `try/catch` handles per row, so one bad row doesn't stop the rest, and nothing fails silently.
- **Idempotent:** existing accounts are skipped, so re-running is safe.
- **Logging** with timestamps for the change record.
- **Splatting** (`New-ADUser @params`) keeps long commands readable.

Initial passwords must reach users securely (in person, or a one-time secret link) and the handover file deleted afterwards. Better still, use **Temporary Access Pass** in Entra ID, or a self-service password setup.

## Functions and modules

Once a script is useful, make its core a function with comment-based help, then group functions in a **module**:

```powershell
function Disable-StaffAccount {
    <#
    .SYNOPSIS
    Disables a leaver's account, removes group memberships and moves it to the Disabled OU.
    .EXAMPLE
    Disable-StaffAccount -SamAccountName sara.ahmadi -WhatIf
    #>
    [CmdletBinding(SupportsShouldProcess)]
    param([Parameter(Mandatory, ValueFromPipeline)][string]$SamAccountName)
    process {
        $user = Get-ADUser $SamAccountName -Properties MemberOf
        if ($PSCmdlet.ShouldProcess($SamAccountName, 'Disable and move to Disabled OU')) {
            $user.MemberOf | Set-Content "C:\Logs\leavers\$SamAccountName-groups.txt"    # record before removing
            $user.MemberOf | ForEach-Object { Remove-ADGroupMember -Identity $_ -Members $user -Confirm:$false }
            Disable-ADAccount $user
            Set-ADUser $user -Description "Disabled $(Get-Date -Format yyyy-MM-dd) by $env:USERNAME"
            Move-ADObject $user -TargetPath 'OU=Disabled,DC=corp,DC=mati-tech,DC=info'
        }
    }
}
```

Save related functions in `StaffAdmin.psm1` with a manifest (`New-ModuleManifest`), put the module in Git, and install it on admin workstations.

## Scheduling and secrets

- Run scheduled scripts (nightly reports, stale-account clean-up) as a **gMSA** with only the permissions they need, not as a person or Domain Admin:

```powershell
$action  = New-ScheduledTaskAction -Execute 'pwsh.exe' -Argument '-NoProfile -File C:\Scripts\Report-StaleAccounts.ps1'
$trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday -At 6am
$principal = New-ScheduledTaskPrincipal -UserId 'CORP\gmsa-reports$' -LogonType Password
Register-ScheduledTask -TaskName 'Stale account report' -Action $action -Trigger $trigger -Principal $principal
```

- **Never** put passwords in scripts. Use gMSAs, or the **SecretManagement** module with a vault (Azure Key Vault, KeePass, the local SecretStore).
- Keep scripts in **Git** with reviews; sign them if your execution policy requires it; test against a lab or a test OU first.
- **PSScriptAnalyzer** (`Invoke-ScriptAnalyzer -Path .\script.ps1`) finds common problems.

## Common mistakes

- **No `-WhatIf` and no test run** on bulk changes.
- **Silent failures** because errors weren't caught or logged.
- **Passwords in plain text** in scripts or emailed CSV files.
- **Scripts running as a Domain Admin** account with a password that never changes.

## Try it

1. Add a check to the onboarding script that fails the row if the department has no group mapping.
2. Write a one-line command that disables every user in a CSV column `SamAccountName`, with a preview first.

Possible answers: 1. After finding the OU: `if (-not $groupsByDepartment.ContainsKey($row.Department)) { throw "No group mapping for department '$($row.Department)'" }`. 2. `Import-Csv .\leavers.csv | ForEach-Object { Disable-ADAccount -Identity $_.SamAccountName -WhatIf }`, then run again without `-WhatIf` (or pipe the names into `Disable-StaffAccount`).

## Summary

- Bulk work belongs in scripts: CSV in, accounts and logs out.
- Safe scripts have parameters and validation, `-WhatIf` via `SupportsShouldProcess`, `try/catch` with `Stop`, idempotent checks and logging.
- Grow scripts into functions and modules kept in Git; run scheduled tasks as gMSAs; keep secrets in vaults.

## Key terms

- **CmdletBinding / SupportsShouldProcess:** Makes a script or function behave like a cmdlet, with -WhatIf and -Confirm.
- **Splatting:** Passing parameters to a command from a hashtable with `@`.
- **try / catch:** Handling errors in a block of code.
- **Module:** A package of PowerShell functions.
- **PSScriptAnalyzer:** A static analysis tool for PowerShell scripts.
