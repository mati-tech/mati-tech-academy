---
title: Building a domain
module: 2
position: 2
minutes: 35
objectives:
  - Install AD DS and promote the first domain controller of a new forest
  - Check that the domain and DNS work after promotion
  - Join Windows clients and servers to the domain
  - Add a second domain controller and verify replication
skills: [active-directory, windows-server-administration]
sources:
  - title: "Microsoft Learn: Install Active Directory Domain Services"
    url: https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/deploy/install-active-directory-domain-services--level-100-
  - title: "Microsoft Learn: Install-ADDSForest"
    url: https://learn.microsoft.com/en-us/powershell/module/addsdeployment/install-addsforest
  - title: "Microsoft Learn: Add-Computer"
    url: https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.management/add-computer
---

## Why this matters

Building a domain is a one-time job in a real organisation, but every administrator should do it in a lab: it shows how AD, DNS and sign-in fit together, and gives you the environment for everything else in this course.

## Before you start

On DC01 (from lesson 1.1): a static IP (10.0.0.10), DNS pointing to itself (10.0.0.10), the final computer name, correct time zone, updates installed. Decide the domain name, for example `corp.mati-tech.info` (NetBIOS name `CORP`).

## Promote the first domain controller

```powershell
Install-WindowsFeature -Name AD-Domain-Services -IncludeManagementTools

Install-ADDSForest `
    -DomainName "corp.mati-tech.info" `
    -DomainNetbiosName "CORP" `
    -InstallDns `
    -ForestMode "WinThreshold" -DomainMode "WinThreshold" `
    -SafeModeAdministratorPassword (Read-Host -AsSecureString "DSRM password")
```

(The backtick `` ` `` continues a long command on the next line.) `WinThreshold` is the Windows Server 2016 functional level, the most compatible choice if older DCs might join; Windows Server 2025 also offers its own 2025 functional level when all DCs run 2025. The **DSRM password** is for Directory Services Restore Mode, used in recovery (module 5): store it in your password vault.

The server restarts as a domain controller. Sign in as `CORP\Administrator`.

In the graphical way, Server Manager shows a flag after installing AD DS: "Promote this server to a domain controller" → Add a new forest.

## Check it works

```powershell
Get-ADDomain | Select-Object DNSRoot, NetBIOSName, DomainMode
Get-ADDomainController | Select-Object HostName, IPv4Address, IsGlobalCatalog, Site
Resolve-DnsName -Type SRV _ldap._tcp.dc._msdcs.corp.mati-tech.info
dcdiag /q                              # only shows errors; no output is good
```

Also set a **DNS forwarder** so the DC can resolve internet names (for example to your ISP's or a trusted public resolver), and create a **reverse lookup zone** for 10.0.0.0/24:

```powershell
Set-DnsServerForwarder -IPAddress 1.1.1.1, 9.9.9.9
Add-DnsServerPrimaryZone -NetworkId "10.0.0.0/24" -ReplicationScope Forest
```

## Join computers

The computer must use the DC as its DNS server. On CL01 (as local admin):

```powershell
Set-DnsClientServerAddress -InterfaceAlias "Ethernet" -ServerAddresses 10.0.0.10
Add-Computer -DomainName "corp.mati-tech.info" -Credential CORP\Administrator -Restart
```

Or graphically: Settings → System → About → Domain or workgroup → Change → Domain. New computers land in the default **Computers** container; you'll move them to OUs (lesson 2.3) or pre-create the computer account in the right OU, or redirect the default with `redircmp`.

Join SRV01 the same way (on Server Core, with `sconfig` option 1 or `Add-Computer`).

## Add a second domain controller

On SRV01 (or a new DC02), with DNS pointing to DC01:

```powershell
Install-WindowsFeature -Name AD-Domain-Services -IncludeManagementTools
Install-ADDSDomainController -DomainName "corp.mati-tech.info" -InstallDns `
    -Credential (Get-Credential CORP\Administrator) `
    -SafeModeAdministratorPassword (Read-Host -AsSecureString "DSRM password")
```

Afterwards, set each DC's DNS client to the **other** DC first and itself second (or `127.0.0.1` second), and give clients both DCs as DNS servers (through DHCP, module 3).

Check replication:

```powershell
repadmin /replsummary                  # failures per DC; should be 0
repadmin /showrepl
Get-ADReplicationFailure -Target DC01
```

Create a test user on one DC and check it appears on the other within seconds.

## Common mistakes

- **Promoting a DC with DNS pointing to the internet**, so SRV records can't be registered or found.
- **Losing the DSRM password.**
- **Forgetting forwarders**, so domain computers can't reach websites.
- **Cloning VMs without Sysprep** before joining them: duplicate SIDs and names cause errors (use generalised templates).

## Try it

1. After promotion, `dcdiag` reports DNS errors and clients can't find the domain. Which two settings do you check first on the DC?
2. Write the commands to check, from your admin workstation, that both DCs are healthy and replicating.

Possible answers: 1. The DC's own DNS client settings (should point to itself/another DC, not a public resolver) and that the DNS zone `corp.mati-tech.info` and `_msdcs` records exist (restart the Netlogon service to re-register records). 2. `dcdiag /s:DC01 /q`, `dcdiag /s:DC02 /q`, `repadmin /replsummary`, and `Get-ADDomainController -Filter * | Select-Object HostName, IPv4Address, IsGlobalCatalog`.

## Summary

- Install the AD DS role, then promote with `Install-ADDSForest` (first DC) or `Install-ADDSDomainController` (more DCs); store the DSRM password safely.
- Verify with `Get-ADDomain`, SRV lookups, `dcdiag` and `repadmin`; add forwarders and a reverse zone.
- Computers join with `Add-Computer` once they use the domain DNS servers.

## Key terms

- **Promotion:** Turning a server into a domain controller.
- **Functional level:** The feature set a domain or forest can use, limited by the oldest DC version.
- **DSRM:** Directory Services Restore Mode, a recovery mode for DCs with its own password.
- **dcdiag / repadmin:** Tools for checking DC health and replication.
- **DNS forwarder:** A DNS server to which unknown queries are passed.
