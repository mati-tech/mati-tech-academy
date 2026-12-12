---
title: DNS and DHCP on Windows Server
module: 3
position: 2
minutes: 30
objectives:
  - Manage AD-integrated DNS zones, records, forwarders and scavenging
  - Configure DHCP scopes, options, reservations and exclusions
  - Authorise DHCP in Active Directory and set up failover
  - Troubleshoot name resolution and address problems
skills: [windows-server-administration]
sources:
  - title: "Microsoft Learn: DNS Server PowerShell module"
    url: https://learn.microsoft.com/en-us/powershell/module/dnsserver/
  - title: "Microsoft Learn: DHCP Server PowerShell module"
    url: https://learn.microsoft.com/en-us/powershell/module/dhcpserver/
  - title: "Microsoft Learn: DHCP failover"
    url: https://learn.microsoft.com/en-us/windows-server/networking/technologies/dhcp/dhcp-failover
---

## Why this matters

If DNS breaks, nothing works: sign-in, Group Policy, file shares, websites. If DHCP breaks, new devices get no address. In most Windows networks both run on the domain controllers or nearby servers, and Windows administrators are expected to manage them.

## AD-integrated DNS

When DNS is installed with AD DS, zones are stored **in Active Directory** and replicate with it: every DC with DNS has the zone, and updates can be **secure dynamic updates** (only domain members can register or update their own records).

```powershell
Get-DnsServerZone
Get-DnsServerResourceRecord -ZoneName "corp.mati-tech.info" -RRType A

Add-DnsServerResourceRecordA -ZoneName "corp.mati-tech.info" -Name "intranet" -IPv4Address 10.0.0.20 -CreateDnsPtr
Add-DnsServerResourceRecordCName -ZoneName "corp.mati-tech.info" -Name "files" -HostNameAlias "srv01.corp.mati-tech.info"
Remove-DnsServerResourceRecord -ZoneName "corp.mati-tech.info" -Name "oldprinter" -RRType A
```

- **Forwarders** send other queries to upstream resolvers; **conditional forwarders** send queries for a specific domain (a partner's AD) to its DNS servers.
- **Scavenging** removes stale dynamically registered records (old laptops): enable it on the zone and on one server, with sensible intervals (for example 7 + 7 days), or old records keep pointing to wrong addresses.

```powershell
Add-DnsServerConditionalForwarderZone -Name "partner.example.org" -MasterServers 192.0.2.53 -ReplicationScope Forest
Set-DnsServerZoneAging -Name "corp.mati-tech.info" -Aging $true -NoRefreshInterval 7.00:00:00 -RefreshInterval 7.00:00:00
```

**Split-brain DNS:** if your AD domain is a subdomain (`corp.mati-tech.info`), the public website `mati-tech.info` is resolved by public DNS through forwarders; no extra work needed. That's one reason to use a subdomain.

## DHCP

```powershell
Install-WindowsFeature DHCP -IncludeManagementTools -ComputerName DC01
Add-DhcpServerInDC -DnsName "dc01.corp.mati-tech.info" -IPAddress 10.0.0.10     # authorise in AD

Add-DhcpServerv4Scope -ComputerName DC01 -Name "Kabul LAN" `
    -StartRange 10.0.0.100 -EndRange 10.0.0.200 -SubnetMask 255.255.255.0 -LeaseDuration 8.00:00:00
Set-DhcpServerv4OptionValue -ComputerName DC01 -ScopeId 10.0.0.0 `
    -Router 10.0.0.1 -DnsServer 10.0.0.10, 10.0.0.11 -DnsDomain "corp.mati-tech.info"
Add-DhcpServerv4ExclusionRange -ComputerName DC01 -ScopeId 10.0.0.0 -StartRange 10.0.0.100 -EndRange 10.0.0.109
Add-DhcpServerv4Reservation -ComputerName DC01 -ScopeId 10.0.0.0 -IPAddress 10.0.0.150 -ClientId "00-15-5D-01-02-03" -Description "Reception printer"

Get-DhcpServerv4Lease -ComputerName DC01 -ScopeId 10.0.0.0
Get-DhcpServerv4ScopeStatistics -ComputerName DC01
```

- **Authorisation** in AD prevents unauthorised Windows DHCP servers from serving the domain (it doesn't stop a home router plugged into the network: use DHCP snooping on switches).
- **Options:** router (003), DNS servers (006), domain name (015). Give clients the **domain DNS servers**.
- **Exclusions** keep addresses free for static devices; **reservations** give a device the same address every time.
- **Different subnets** need a **DHCP relay** (IP helper) on the router, since DHCP uses broadcasts.
- Watch **scope utilisation**; a full scope means new devices get no address.

### Failover

Two DHCP servers can share scopes:

```powershell
Add-DhcpServerv4Failover -ComputerName DC01 -PartnerServer DC02 -Name "DC01-DC02" `
    -ScopeId 10.0.0.0 -LoadBalancePercent 50 -SharedSecret (Read-Host "Shared secret") -AutoStateTransition $true
```

**Load balance** mode splits the work; **hot standby** keeps the partner as a reserve (good for a branch with a central backup).

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Address 169.254.x.x (APIPA) | No DHCP answer: server running? scope full? relay on the router? |
| Wrong DNS servers on the client | DHCP scope options; `ipconfig /all` |
| Name doesn't resolve | `Resolve-DnsName name -Server 10.0.0.10`; does the record exist? stale record? |
| Resolves to an old address | Scavenging; `ipconfig /flushdns` on the client; `Clear-DnsServerCache` on the server |
| Internet names fail, internal work | Forwarders on the DNS servers |

```powershell
ipconfig /all
ipconfig /release; ipconfig /renew
ipconfig /registerdns
Resolve-DnsName dc01.corp.mati-tech.info
Test-NetConnection srv01 -Port 445
```

## Common mistakes

- **Giving clients public DNS servers** in DHCP options.
- **No scavenging**, so DNS fills with stale records.
- **A single DHCP server** with no failover.
- **Forgetting the DHCP relay** for a new VLAN.

## Try it

1. Users on a new VLAN (10.0.20.0/24) get 169.254.x.x addresses, while the old VLAN works. What two things are likely missing?
2. A printer's IP keeps changing, so print jobs fail. What do you configure?

Possible answers: 1. A DHCP scope for 10.0.20.0/24 (with its options) and a DHCP relay/IP helper on the VLAN's router interface pointing to the DHCP servers. 2. A DHCP reservation for the printer's MAC address (and a DNS record, or use its name in the print queue).

## Summary

- AD-integrated DNS replicates with AD and supports secure dynamic updates; use forwarders, conditional forwarders and scavenging.
- DHCP needs authorisation, scopes with correct options (domain DNS servers), exclusions, reservations, relays for other subnets, and failover.
- 169.254 addresses mean no DHCP; name problems are checked with `Resolve-DnsName` against the domain DNS servers.

## Key terms

- **AD-integrated zone:** A DNS zone stored and replicated in Active Directory.
- **Scavenging:** Automatic removal of stale DNS records.
- **Conditional forwarder:** Forwards queries for a specific domain to specific servers.
- **Scope / reservation / exclusion:** An address range / a fixed address for a device / addresses DHCP won't give out.
- **DHCP relay:** A router function that forwards DHCP broadcasts to a server on another subnet.
- **APIPA:** The 169.254.x.x address Windows assigns when DHCP fails.
