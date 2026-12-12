---
title: Managing servers locally and remotely
module: 1
position: 2
minutes: 30
objectives:
  - Use Server Manager to add servers and install roles and features
  - Manage servers with Windows Admin Center and RSAT
  - Enable and use PowerShell remoting and Remote Desktop safely
  - Install roles and features with PowerShell
skills: [windows-server-administration]
sources:
  - title: "Microsoft Learn: Install or uninstall roles, role services, or features"
    url: https://learn.microsoft.com/en-us/windows-server/administration/server-manager/install-or-uninstall-roles-role-services-or-features
  - title: "Microsoft Learn: Windows Admin Center overview"
    url: https://learn.microsoft.com/en-us/windows-server/manage/windows-admin-center/overview
  - title: "Microsoft Learn: Running remote commands (PowerShell)"
    url: https://learn.microsoft.com/en-us/powershell/scripting/learn/remoting/running-remote-commands
---

## Why this matters

Administrators don't walk to the server room or log on to every server's desktop. They manage dozens of servers from one admin workstation, which is faster, works with Server Core, and is more secure (fewer interactive logons on servers).

## Server Manager

On Desktop Experience, Server Manager opens at sign-in. Useful parts:

- **Add other servers to manage** (by name, from AD, or by IP), then group them.
- **Manage → Add Roles and Features** to install roles on any managed server, including Server Core.
- **Dashboard** shows events, services and performance alerts per role.

## Windows Admin Center

A free, browser-based tool from Microsoft. Install it on an admin PC or a gateway server, then connect to servers (and Windows 10/11 clients, clusters and Azure VMs). It covers files, certificates, events, firewall, roles and features, registry, services, storage, updates, PowerShell, and Remote Desktop in the browser. It's the most convenient way to manage Server Core.

## RSAT on the admin workstation

**Remote Server Administration Tools** add the classic consoles (Active Directory Users and Computers, DNS, DHCP, Group Policy Management) and the PowerShell modules to Windows 11:

```powershell
# On Windows 11, as administrator
Get-WindowsCapability -Online -Name "Rsat.*" | Select-Object Name, State
Add-WindowsCapability -Online -Name "Rsat.ActiveDirectory.DS-LDS.Tools~~~~0.0.1.0"
Add-WindowsCapability -Online -Name "Rsat.GroupPolicy.Management.Tools~~~~0.0.1.0"
Add-WindowsCapability -Online -Name "Rsat.Dns.Tools~~~~0.0.1.0"
```

## Installing roles with PowerShell

```powershell
Get-WindowsFeature | Where-Object Installed          # what's installed
Get-WindowsFeature -Name *DHCP*                       # find feature names

Install-WindowsFeature -Name DHCP -IncludeManagementTools
Install-WindowsFeature -Name FS-FileServer, FS-DFS-Namespace -ComputerName SRV01
Uninstall-WindowsFeature -Name Web-Server
```

`-ComputerName` installs on a remote server; `-WhatIf` shows what would happen. Some roles need a restart (`-Restart`).

## PowerShell remoting

PowerShell remoting (WinRM, port 5985 HTTP inside a domain with Kerberos encryption, or 5986 HTTPS) is enabled by default on Windows Server.

```powershell
Enter-PSSession -ComputerName SRV01            # interactive remote prompt, like SSH
Get-Service -Name LanmanServer
Exit-PSSession

# run a command on many servers at once
Invoke-Command -ComputerName SRV01, DC01 -ScriptBlock {
    Get-CimInstance Win32_OperatingSystem | Select-Object CSName, LastBootUpTime
}
```

Before domain-joining, remoting to a workgroup server needs extra configuration (`TrustedHosts`), which is one reason to join servers to the domain early. PowerShell 7 can also remote over **SSH**, which works across Windows, Linux and macOS.

## Remote Desktop

For tasks that need the desktop, enable Remote Desktop (`sconfig` option 7, or Server Manager → Local Server). Keep **Network Level Authentication** on, never expose RDP (port 3389) directly to the internet (use a VPN or a Remote Desktop Gateway), and sign out instead of disconnecting.

## A good admin setup

- A dedicated **admin workstation** with RSAT, Windows Admin Center and PowerShell 7.
- **Separate admin accounts** (for example `admin-mati`), not your everyday account (module 4).
- Manage servers remotely; log on interactively only when necessary.

## Common mistakes

- **Logging on to servers to browse the web or read email.**
- **RDP open to the internet.**
- **Installing everything on one server**, so a single failure stops all services.
- **Unnecessary roles left installed**, adding attack surface.

## Try it

1. Write the PowerShell to install the DNS Server role with its tools on SRV01 from your admin PC, and preview it first.
2. You need to check free disk space on 20 servers. Which approach do you use?

Possible answers: 1. `Install-WindowsFeature -Name DNS -IncludeManagementTools -ComputerName SRV01 -WhatIf`, then run it without `-WhatIf`. 2. `Invoke-Command -ComputerName (list or Get-ADComputer query) -ScriptBlock { Get-Volume | Select-Object DriveLetter, SizeRemaining, Size }`, or Windows Admin Center's views; not 20 RDP sessions.

## Summary

- Server Manager, Windows Admin Center and RSAT manage many servers from one place.
- `Install-WindowsFeature` installs roles locally or remotely, with `-WhatIf` to preview.
- PowerShell remoting (`Enter-PSSession`, `Invoke-Command`) is the administrator's main remote tool.
- Use RDP sparingly and never expose it to the internet.

## Key terms

- **Server Manager:** The built-in console for managing roles and servers.
- **Windows Admin Center:** A browser-based management tool for Windows servers and clients.
- **RSAT:** Remote Server Administration Tools for Windows clients.
- **WinRM / PowerShell remoting:** The protocol and feature for running PowerShell on remote computers.
- **Network Level Authentication:** Requires authentication before an RDP session is created.
