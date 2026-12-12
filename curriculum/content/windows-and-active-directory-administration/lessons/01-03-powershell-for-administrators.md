---
title: PowerShell for administrators
module: 1
position: 3
minutes: 35
objectives:
  - Use cmdlets with the Verb-Noun pattern and find commands and help
  - Work with objects in the pipeline - filter, select, sort and export
  - Use variables, loops and conditions in short scripts
  - Run PowerShell safely with execution policy and -WhatIf
skills: [powershell-administration]
sources:
  - title: "Microsoft Learn: PowerShell 101"
    url: https://learn.microsoft.com/en-us/powershell/scripting/learn/ps101/00-introduction
  - title: "Microsoft Learn: Differences between Windows PowerShell 5.1 and PowerShell 7"
    url: https://learn.microsoft.com/en-us/powershell/scripting/whats-new/differences-from-windows-powershell
  - title: "Microsoft Learn: about_Execution_Policies"
    url: https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_execution_policies
---

## Why this matters

Everything in Windows administration can be done in PowerShell, and many things can only be done well there: creating 300 accounts from a spreadsheet, finding every computer that hasn't signed in for 90 days, checking a setting on 50 servers. It's the skill that turns a Windows admin into an efficient one.

## Two PowerShells

- **Windows PowerShell 5.1**: built into Windows, `powershell.exe`. Some older modules only work here.
- **PowerShell 7**: modern, cross-platform, `pwsh.exe`, installed separately (`winget install Microsoft.PowerShell`). Use it by default; most Windows modules, including ActiveDirectory, work in it.

## Cmdlets and help

Commands follow **Verb-Noun**: `Get-Service`, `Stop-Process`, `New-ADUser`, `Set-DnsClientServerAddress`.

```powershell
Get-Command -Noun Service             # all commands about services
Get-Command -Verb Get -Module NetTCPIP
Get-Help Get-Service -Examples        # run Update-Help once (as admin) to download help
Get-Service | Get-Member              # what properties and methods do these objects have?
```

Aliases exist (`ls`, `dir`, `cd`, `cat`), but write full names in scripts.

## Objects in the pipeline

Unlike Linux shells, PowerShell passes **objects**, not text, so you filter by property instead of cutting text:

```powershell
Get-Service |
    Where-Object Status -eq 'Stopped' |
    Where-Object StartType -eq 'Automatic' |
    Select-Object Name, DisplayName, Status |
    Sort-Object Name

Get-Process | Sort-Object WorkingSet64 -Descending | Select-Object -First 5 Name, Id, @{n='MB'; e={[math]::Round($_.WorkingSet64 / 1MB)}}

Get-ChildItem C:\Logs -Recurse -File |
    Where-Object LastWriteTime -lt (Get-Date).AddDays(-30) |
    Measure-Object -Property Length -Sum
```

- `Where-Object` filters, `Select-Object` chooses properties (and computed ones with `@{n=...; e={...}}`), `Sort-Object` sorts, `Measure-Object` counts and sums, `Group-Object` groups.
- `$_` (or `$PSItem`) is the current object in a script block.
- Comparison operators: `-eq`, `-ne`, `-gt`, `-lt`, `-like 'web*'`, `-match 'regex'`, `-in`, `-contains`.
- **Filter early:** many cmdlets have a `-Filter` parameter that filters on the server, which is much faster than `Where-Object` afterwards (important for Active Directory).

## Output and export

```powershell
Get-Service | Export-Csv C:\Reports\services.csv -NoTypeInformation
Import-Csv C:\Data\users.csv | Format-Table
Get-Service | ConvertTo-Json | Out-File services.json
Get-Service | Out-GridView                     # interactive table (Desktop Experience)
```

Use `Format-Table`/`Format-List` only at the **end** for display; after formatting, the objects are no longer usable in the pipeline.

## Variables, loops and conditions

```powershell
$servers = 'DC01', 'SRV01'
foreach ($server in $servers) {
    $os = Get-CimInstance -ClassName Win32_OperatingSystem -ComputerName $server
    $uptime = (Get-Date) - $os.LastBootUpTime
    if ($uptime.TotalDays -gt 30) {
        Write-Warning "$server has been up for $([int]$uptime.TotalDays) days - schedule a restart."
    } else {
        Write-Output "$server OK ($([int]$uptime.TotalDays) days)"
    }
}
```

Strings in double quotes expand variables (`"$server"`); single quotes don't. `$(...)` evaluates an expression inside a string.

## Running safely

- **Run as administrator** only when needed.
- `-WhatIf` previews changes; `-Confirm` asks before each one. Supported by most commands that change things.
- **Execution policy** controls running script files. On Windows Server the default is `RemoteSigned` (local scripts run; downloaded ones must be signed). It's a safety net against accidents, not a security boundary.
- Read scripts from the internet before running them; never paste commands you don't understand.
- `Start-Transcript` records a session to a file, useful for change records.

## Common mistakes

- **Treating output as text** (`Select-String` on formatted tables) instead of using properties.
- **`Format-Table` in the middle of a pipeline.**
- **`Where-Object` on huge AD queries** instead of `-Filter`.
- **Running changes on everything without `-WhatIf` first.**

## Try it

1. Write a pipeline that lists services whose name starts with "Win" and that are running, showing only name and status.
2. Export the 10 largest files in `C:\Users` to a CSV with their full path and size in MB.

Possible answers: 1. `Get-Service -Name 'Win*' | Where-Object Status -eq 'Running' | Select-Object Name, Status`. 2. `Get-ChildItem C:\Users -Recurse -File -ErrorAction SilentlyContinue | Sort-Object Length -Descending | Select-Object -First 10 FullName, @{n='MB'; e={[math]::Round($_.Length / 1MB, 1)}} | Export-Csv C:\Reports\largest.csv -NoTypeInformation`.

## Summary

- Use PowerShell 7 by default; cmdlets are Verb-Noun; `Get-Command`, `Get-Help` and `Get-Member` let you discover everything.
- The pipeline passes objects: filter, select, sort, measure, then export or format at the end.
- Variables, `foreach` and `if` make short scripts; use `-WhatIf`, transcripts and care when changing things.

## Key terms

- **Cmdlet:** A PowerShell command in Verb-Noun form.
- **Pipeline:** Passing objects from one command to the next with `|`.
- **Object / property:** Structured data / a named value on an object.
- **Execution policy:** A setting that controls running script files.
- **-WhatIf:** A parameter that shows what a command would do without doing it.
