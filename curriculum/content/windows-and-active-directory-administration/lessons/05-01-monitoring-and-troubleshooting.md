---
title: Monitoring and troubleshooting
module: 5
position: 1
minutes: 35
objectives:
  - Find and filter events in Event Viewer and with PowerShell
  - Monitor performance and services, and centralise logs
  - Follow a method to troubleshoot sign-in, replication and DNS problems
  - Use the key built-in diagnostic tools
skills: [windows-server-administration, active-directory]
sources:
  - title: "Microsoft Learn: Get-WinEvent"
    url: https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.diagnostics/get-winevent
  - title: "Microsoft Learn: Windows Event Forwarding"
    url: https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/use-windows-event-forwarding-to-assist-in-intrusion-detection
  - title: "Microsoft Learn: Troubleshoot Active Directory replication"
    url: https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/troubleshoot-adreplication-guidance
---

## Why this matters

When something breaks, users call within minutes. Good administrators find the cause quickly because they know where Windows writes what happened and they follow a method instead of guessing. Monitoring catches many problems (a full disk, failing replication) before users notice at all.

## Event logs

Windows records events in logs:

- **System:** drivers, services, restarts, disk errors.
- **Application:** application errors.
- **Security:** sign-ins, account changes, permission use (needs audit policy).
- **Directory Service, DNS Server, DFS Replication** on DCs.
- **Applications and Services Logs → Microsoft → Windows → …** for components (GroupPolicy, TerminalServices, WindowsUpdateClient).

Useful event IDs:

| ID | Log | Meaning |
| --- | --- | --- |
| 4624 / 4625 | Security | Successful / failed sign-in (logon type 2 interactive, 3 network, 10 RDP) |
| 4740 | Security (PDC) | Account locked out |
| 4720 / 4726 | Security | User created / deleted |
| 4728, 4732, 4756 | Security | Member added to a security group |
| 1074 / 6008 | System | Planned restart (who, why) / unexpected shutdown |
| 7036 / 7034 | System | Service state change / service crashed |

```powershell
# last 20 errors in the System log
Get-WinEvent -FilterHashtable @{LogName='System'; Level=2} -MaxEvents 20 |
    Select-Object TimeCreated, Id, ProviderName, Message

# failed sign-ins in the last 24 hours on a server
Get-WinEvent -ComputerName SRV01 -FilterHashtable @{LogName='Security'; Id=4625; StartTime=(Get-Date).AddDays(-1)} |
    Select-Object TimeCreated, @{n='User'; e={$_.Properties[5].Value}}, @{n='Source'; e={$_.Properties[19].Value}}

# who restarted the server and why
Get-WinEvent -FilterHashtable @{LogName='System'; Id=1074} -MaxEvents 5 | Format-List TimeCreated, Message
```

`-FilterHashtable` filters at the source, so it's fast. Configure **Advanced Audit Policy** by GPO (Computer Configuration → Policies → Windows Settings → Security Settings → Advanced Audit Policy Configuration) so the important events are recorded, and increase Security log sizes.

## Centralising logs

Logs on individual servers are lost when the server fails or an attacker clears them. Forward them:

- **Windows Event Forwarding (WEF)**: built in; computers send selected events to a collector server, configured by GPO.
- A **SIEM** or log platform (Microsoft Sentinel, Wazuh, Elastic, Splunk, Graylog) collects, searches and alerts.

## Performance and services

- **Task Manager** and **Resource Monitor** for a quick look (CPU, memory, disk queue, network per process).
- **Performance Monitor** for counters over time (for example `\Processor(_Total)\% Processor Time`, `\Memory\Available MBytes`, `\LogicalDisk(*)\% Free Space`); Data Collector Sets record them.
- **Windows Admin Center** shows performance history.

```powershell
Get-Counter '\Processor(_Total)\% Processor Time', '\Memory\Available MBytes' -SampleInterval 2 -MaxSamples 5
Get-Volume | Select-Object DriveLetter, @{n='FreeGB'; e={[math]::Round($_.SizeRemaining / 1GB, 1)}}, @{n='SizeGB'; e={[math]::Round($_.Size / 1GB, 1)}}
Get-Service | Where-Object { $_.StartType -eq 'Automatic' -and $_.Status -ne 'Running' }
```

A monitoring system (Zabbix, PRTG, Checkmk, Prometheus with windows_exporter, or Azure Monitor) should alert on: disk space, stopped automatic services, CPU/memory over time, DC replication, certificate expiry, failed backups.

## A troubleshooting method

1. **Define the problem precisely:** who, what, since when, what changed? One user or everyone? One site?
2. **Check the obvious:** network connection, DNS, time, account locked or expired, recent changes.
3. **Read the evidence:** event logs on client and server, error messages (exact text and codes).
4. **Form a hypothesis and test it** one change at a time.
5. **Fix, verify with the user, and document** (ticket, knowledge base, root cause).

## Common scenarios

**"I can't sign in."**

```powershell
Get-ADUser sara.ahmadi -Properties LockedOut, Enabled, PasswordExpired, AccountExpirationDate, LastBadPasswordAttempt
```

Then check: the computer's secure channel (`Test-ComputerSecureChannel`), time on the PC, DNS settings (`nltest /dsgetdc:corp.mati-tech.info`), and event 4625 on the DC for the failure reason (status codes such as `0xC000006A` wrong password, `0xC0000234` locked out).

**Replication problems** (changes made on one DC don't appear on another):

```powershell
repadmin /replsummary
repadmin /showrepl DC02
dcdiag /s:DC02 /test:replications
dcdiag /test:dns /v
```

Usual causes: DNS problems, firewall between sites, time skew, a DC offline too long (**tombstone lifetime**, 180 days: a DC that hasn't replicated for longer must be removed and rebuilt, not brought back).

**DNS problems:**

```powershell
Resolve-DnsName srv01.corp.mati-tech.info -Server 10.0.0.10
Resolve-DnsName -Type SRV _ldap._tcp.dc._msdcs.corp.mati-tech.info
Test-NetConnection dc01 -Port 389
```

**"The network drive is slow / unavailable":** `Test-NetConnection srv01 -Port 445`, SMB sessions on the server (`Get-SmbSession`), disk and network counters on the file server, and recent changes to the share or its permissions.

## Common mistakes

- **Guessing and changing several things at once.**
- **Rebooting before collecting evidence**, losing the state.
- **Small Security logs** that overwrite important events within hours.
- **No central logging**, so an attacker clearing a log erases the trail.

## Try it

1. Users at the Herat site sign in very slowly since Monday; Kabul is fine. What do you check?
2. Write a PowerShell command that shows the last 10 times the server restarted unexpectedly.

Possible answers: 1. What changed on Monday; whether Herat clients find a local DC (`nltest /dsgetdc:` shows the DC and site) or are using a distant one; the site and subnet definitions in AD Sites and Services (is Herat's subnet assigned to the Herat site?); the Herat DC's health (`dcdiag`, replication, DNS); the WAN link; and Group Policy processing time in the GroupPolicy operational log. 2. `Get-WinEvent -FilterHashtable @{LogName='System'; Id=6008} -MaxEvents 10 | Select-Object TimeCreated, Message`.

## Summary

- Event logs (System, Application, Security, component logs) record what happened; filter them with `Get-WinEvent -FilterHashtable`; set audit policy and log sizes.
- Centralise logs with WEF or a SIEM; monitor disks, services, performance, replication and backups.
- Troubleshoot methodically: define, check the obvious, read evidence, test one change, document.
- Know the tools: `repadmin`, `dcdiag`, `nltest`, `Resolve-DnsName`, `Test-NetConnection`.

## Key terms

- **Event ID:** A number identifying a type of event.
- **Advanced Audit Policy:** Detailed settings for which security events are recorded.
- **Windows Event Forwarding:** Built-in forwarding of events to a collector.
- **SIEM:** Security information and event management system for collecting and analysing logs.
- **Tombstone lifetime:** How long deleted objects are kept; a DC offline longer must not rejoin replication.
