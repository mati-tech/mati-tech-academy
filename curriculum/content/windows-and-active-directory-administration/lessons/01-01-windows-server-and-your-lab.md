---
title: Windows Server and your lab
module: 1
position: 1
minutes: 30
preview: true
objectives:
  - Explain what Windows Server is used for in organisations
  - Compare editions, licensing basics and Server Core vs Desktop Experience
  - Build a virtual lab with a server and a client
  - Complete the first configuration steps of a new server
skills: [windows-server-administration]
sources:
  - title: "Microsoft Learn: Windows Server 2025 editions comparison"
    url: https://learn.microsoft.com/en-us/windows-server/get-started/editions-comparison
  - title: "Microsoft Evaluation Center: Windows Server 2025"
    url: https://www.microsoft.com/en-us/evalcenter/evaluate-windows-server-2025
  - title: "Microsoft Learn: Install Server Core"
    url: https://learn.microsoft.com/en-us/windows-server/get-started/install-server-core
---

## Why this matters

Most schools, ministries, hospitals, banks and companies run their staff accounts and computers on Windows networks managed with Active Directory. When someone can't log in, a shared folder is missing, or a laptop is stolen, a Windows administrator fixes it. These are among the most in-demand IT jobs, and the skills transfer to the cloud with Microsoft Entra ID and Azure.

## What Windows Server does

Windows Server runs **roles** that provide services to a network:

| Role | Provides |
| --- | --- |
| Active Directory Domain Services (AD DS) | Central user accounts, computers, groups, sign-in |
| DNS Server | Name resolution, required by Active Directory |
| DHCP Server | Automatic IP addresses for devices |
| File and Storage Services | Shared folders, quotas, DFS |
| Print and Document Services | Shared printers |
| Hyper-V | Virtual machines |
| Web Server (IIS) | Websites and web apps |
| Remote Desktop Services | Remote desktops and apps |
| Windows Server Update Services (WSUS) | Central updates (deprecated, still supported) |

## Editions and installation options

- **Standard:** for physical or lightly virtualised servers; licence covers 2 VMs.
- **Datacenter:** unlimited VMs on the licensed host, plus features such as Storage Spaces Direct and software-defined networking. **Datacenter: Azure Edition** adds hotpatching on Azure and Azure Local.
- **Essentials:** small businesses (limited users), sold through hardware partners.

Licensing is per physical CPU core plus **Client Access Licences (CALs)** for users or devices; check with a licensing partner for real deployments.

Installation options:

- **Server Core:** no desktop. Smaller, fewer updates and a smaller attack surface; managed remotely or with PowerShell. Recommended for domain controllers, DNS, DHCP and file servers.
- **Server with Desktop Experience:** full graphical interface. Easier to learn; needed by some applications.

You can't switch between them after installation, so decide first.

The current version is **Windows Server 2025** (released November 2024); 2022 and 2019 are still widely used. Each gets about 5 years of mainstream and 5 years of extended support in the Long-Term Servicing Channel.

## Build a lab

A lab lets you practise and break things safely:

```text
Host computer (Hyper-V, VirtualBox or VMware)
 └── internal network "LabNet" 10.0.0.0/24
       ├── DC01   Windows Server 2025 (Desktop Experience)   10.0.0.10   later: domain controller, DNS, DHCP
       ├── SRV01  Windows Server 2025 (Server Core)           10.0.0.11   later: file server
       └── CL01   Windows 11 Enterprise evaluation             DHCP        a user's computer
```

1. Download the evaluation ISOs (180-day Windows Server, 90-day Windows 11 Enterprise) from the Microsoft Evaluation Center.
2. Create the VMs: 2 vCPU and 4 GB RAM for servers (2 GB is enough for Server Core), 4 GB for the client; 60 GB dynamic disks.
3. Put them on an internal or NAT network so your lab DHCP and DNS don't interfere with your home or office network.
4. Take a **checkpoint/snapshot** after installation so you can go back.

## First steps on a new server

On Desktop Experience use Server Manager → Local Server; on Server Core use `sconfig` (a text menu that opens by default). Either way, or with PowerShell as administrator:

```powershell
Rename-Computer -NewName "DC01" -Restart

# after restart: static IP and DNS (the DC will be its own DNS server later)
New-NetIPAddress -InterfaceAlias "Ethernet" -IPAddress 10.0.0.10 -PrefixLength 24 -DefaultGateway 10.0.0.1
Set-DnsClientServerAddress -InterfaceAlias "Ethernet" -ServerAddresses 10.0.0.10

Set-TimeZone -Id "Afghanistan Standard Time"      # choose yours: Get-TimeZone -ListAvailable
Get-NetIPConfiguration
```

Then install updates and set a strong local Administrator password. Servers providing network services need **static IP addresses** (or DHCP reservations).

## Common mistakes

- **Choosing Desktop Experience everywhere** out of habit.
- **Lab DHCP leaking into a real network**, giving out wrong addresses to real devices.
- **Dynamic IP addresses on servers.**
- **No snapshots** before risky lab experiments.

## Try it

1. Which installation option would you choose for a new DNS and DHCP server in a branch office, and why?
2. Your lab client gets an address like 192.168.1.50 from your home router instead of the lab. What's wrong?

Possible answers: 1. Server Core: fewer updates and restarts, smaller attack surface, lower resource use; the roles are easy to manage remotely. 2. The VM is connected to a bridged or external network; move it to the internal lab network (and once the lab DHCP is set up, it will get a 10.0.0.x address).

## Summary

- Windows Server provides roles such as AD DS, DNS, DHCP and file services.
- Standard and Datacenter differ mainly in virtualisation rights and advanced features; licences are per core plus CALs.
- Server Core is smaller and safer; Desktop Experience is easier; choose at install time.
- A lab with a server, a Server Core machine and a client on an isolated network is all you need to practise.

## Key terms

- **Role / feature:** A major service a server provides / a supporting component.
- **Server Core:** Windows Server without the desktop interface.
- **CAL:** Client Access Licence for users or devices connecting to a server.
- **sconfig:** The text-based configuration tool on Server Core.
- **Checkpoint (snapshot):** A saved state of a VM to return to.
