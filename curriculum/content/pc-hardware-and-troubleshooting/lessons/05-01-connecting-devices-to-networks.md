---
title: Connecting devices to networks
module: 5
position: 1
minutes: 25
objectives:
  - Configure wired and wireless connections and IP settings
  - Troubleshoot connectivity with ipconfig, ping, nslookup and tracert
  - Map network drives and share resources safely
skills: [desktop-support, hardware-troubleshooting]
sources:
  - title: "Microsoft Support: Fix Wi-Fi connection issues in Windows"
    url: https://support.microsoft.com/en-us/windows/fix-wi-fi-connection-issues-in-windows-9424a1f7-6a3b-65a6-4d78-7f07eee84d2c
  - title: "Microsoft Learn: ipconfig"
    url: https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/ipconfig
  - title: "Wi-Fi Alliance: Security"
    url: https://www.wi-fi.org/discover-wi-fi/security
---

## Why this matters

"The internet is down" is the most common ticket of all. Usually only one device or one setting is wrong. A technician who can work from the cable up to DNS in a few commands solves it before the user finishes explaining.

## Getting connected

- **Wired:** Ethernet cable (Cat5e/Cat6) to a wall port or switch; link lights on the port show a connection.
- **Wireless:** choose the SSID, enter the key (WPA2/**WPA3**-Personal) or sign in with corporate credentials/certificates (WPA2/WPA3-Enterprise, 802.1X). 2.4 GHz reaches further; 5 and 6 GHz are faster but shorter range.
- **IP settings:** almost always **DHCP**, which gives an IP address, subnet mask, default gateway and DNS servers. Static addresses for printers and servers.

## Commands, bottom up

```text
ipconfig /all           # address, gateway, DNS, DHCP server, MAC
ping 192.168.1.1        # can I reach the gateway?
ping 8.8.8.8            # can I reach the internet by IP?
nslookup example.com    # does DNS work?
tracert example.com     # where does the path stop?
ipconfig /release && ipconfig /renew   # new DHCP lease
ipconfig /flushdns      # clear cached DNS answers
```

Linux/macOS equivalents: `ip addr`, `ip route`, `ping`, `dig` or `nslookup`, `traceroute`.

## Reading the results

| Finding | Meaning |
| --- | --- |
| Address **169.254.x.x** (APIPA) | No DHCP response: cable, Wi-Fi association, VLAN or DHCP server problem |
| Can ping gateway, not 8.8.8.8 | Problem beyond the local network (router, ISP, firewall) |
| Can ping 8.8.8.8, but names fail | **DNS** problem |
| Works by IP for one site only | That site, proxy or firewall rule |
| Duplicate IP warning | Static address conflicting with DHCP |
| Wi-Fi connected, "no internet" | Captive portal, DNS, or the gateway itself offline |

Other checks: airplane mode, Wi-Fi adapter disabled, driver, VPN interfering, proxy settings, Windows Settings → Network → **Network reset** as a last resort.

## Sharing and mapping drives

- **Map a network drive:** File Explorer → This PC → Map network drive → `\\server\share`, or `net use Z: \\server\share /persistent:yes`.
- Permissions combine **share permissions** and **NTFS permissions**; the most restrictive wins.
- Use the "Private" network profile at home/work and "Public" on untrusted networks (blocks discovery and sharing).
- Prefer central file shares, SharePoint/OneDrive or Google Drive over files shared from personal PCs.

## Common mistakes

- **Starting with DNS** before checking the cable and IP address.
- **Setting static IPs** that clash with DHCP ranges.
- **Joining corporate laptops to unsecured public Wi-Fi without a VPN.**
- **Sharing whole drives with Everyone: Full Control.**

## Try it

`ipconfig` shows IPv4 address 169.254.33.7 and no default gateway on a desktop connected by cable. What's happening and what do you check?

Possible answer: The PC didn't receive a DHCP address (APIPA). Check the cable and link lights, try another wall port or cable, check the switch port and VLAN, then `ipconfig /renew`; if other PCs also fail, the DHCP server or scope (full) is the problem.

## Summary

- Connect by cable or Wi-Fi (WPA3/WPA2, Enterprise with 802.1X); DHCP provides IP settings.
- Troubleshoot bottom up: link, IP address, gateway, internet by IP, DNS, application.
- Map drives with correct share and NTFS permissions; use Private/Public network profiles appropriately.

## Key terms

- **DHCP:** Automatically assigns IP settings.
- **APIPA:** 169.254.x.x self-assigned address when DHCP fails.
- **Default gateway:** The router used to reach other networks.
- **DNS:** Translates names to IP addresses.
- **SSID:** The name of a Wi-Fi network.
