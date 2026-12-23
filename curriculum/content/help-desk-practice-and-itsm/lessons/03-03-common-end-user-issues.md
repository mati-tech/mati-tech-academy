---
title: Common end-user issues
module: 3
position: 3
minutes: 35
objectives:
  - Resolve account and password issues
  - Fix connectivity, email and printing problems
  - Handle slow computers and software issues
skills: [end-user-troubleshooting]
sources:
  - title: "Microsoft: Troubleshoot Outlook connection problems"
    url: https://learn.microsoft.com/en-us/troubleshoot/outlook/connectivity/outlook-connection-issues
  - title: "Microsoft: Fix Wi-Fi connection issues in Windows"
    url: https://support.microsoft.com/en-us/windows/fix-wi-fi-connection-issues-in-windows-9424a1f7-6a3b-65a6-4d78-7f07eee84d2c
  - title: "Apple: If your Mac doesn't connect to the internet"
    url: https://support.apple.com/guide/mac-help/if-your-mac-doesnt-connect-to-the-internet-mchlp1289/mac
---

## Why this matters

A large share of service desk contacts fall into a few categories: accounts and passwords, network access, email, printing, slow devices and application errors. Knowing the usual causes and quick checks for each lets Tier 1 resolve most of them at first contact.

## Accounts and passwords

| Symptom | Usual causes | Checks and fixes |
|---|---|---|
| "My password doesn't work" | Expired, mistyped (Caps Lock, keyboard layout РУ/EN!), changed elsewhere | Verify identity, check account status (locked, expired, disabled) in AD/Entra ID, reset with forced change or guide to self-service reset |
| Account keeps locking | Old password saved on a phone, mapped drive, scheduled task or second device | Find the lockout source (AD lockout events 4740, lockout tools), update saved credentials |
| MFA problems | New phone, lost authenticator, wrong time on phone | Verify identity strongly, re-register MFA per policy |
| No access to a system | Missing group membership, approval needed | Raise an access request with the right approver; never "just add" access |

## Network and Wi-Fi

Work outwards from the device:

```text
1. Is Wi-Fi/Ethernet connected? Airplane mode? Correct network (corporate vs guest)?
2. IP address valid?            ipconfig /all (Windows) · ip addr / ifconfig (Linux, macOS)
   169.254.x.x = no DHCP answer; check cable, Wi-Fi authentication, DHCP scope.
3. Gateway reachable?           ping <gateway>
4. DNS works?                   nslookup intranet.company.local · Resolve-DnsName
5. Service reachable?           Test-NetConnection server -Port 443 · curl -I https://...
6. VPN connected (remote users)? Proxy settings? Captive portal (hotel/airport Wi-Fi)?
Quick fixes: reconnect, forget and rejoin the network, ipconfig /release /renew, ipconfig /flushdns, restart the adapter or router.
```

If many users at one site are affected, it's not a device issue: check monitoring, escalate to the network team and consider a major incident.

## Email

- **Outlook asks for the password repeatedly**: saved old credentials, modern authentication issues, conditional access; clear cached credentials, check sign-in logs.
- **Mail not arriving**: check junk/quarantine, rules, mailbox full (quota), sender blocked; message trace in the admin centre.
- **Can't send**: mailbox full, attachment too large, address typo, sending limits.
- **Phishing reports**: use the report button; don't forward suspicious attachments around; escalate to security.

## Printing

Check scope (one user/one printer/everyone), printer status (paper, toner, jams, offline), print queue (stuck jobs: clear the queue, restart the spooler service), correct printer and driver, network path to the printer or print server. Secure print and "follow-me" printing need the user's badge or PIN.

## Slow computers and software

- **Slow PC**: check CPU, memory and disk in Task Manager/Activity Monitor; free disk space (below 10% hurts); startup apps; pending updates; malware scan; disk health; browser with 80 tabs.
- **Application errors**: exact message, recent updates, does it work for others? Repair or reinstall via the software centre, clear app cache, check licences.
- **After updates**: known issues lists from vendors; roll back if approved.
- **Hardware**: check warranty, swap devices to keep the user working, then repair.

A quick health check you might script for Linux or macOS users (Windows equivalents use PowerShell):

```bash
# file: quickcheck.sh
echo "host: $(hostname)"
echo "uptime: $(uptime -p 2>/dev/null || uptime)"
df -h / | awk 'NR==2 {print "disk /: " $5 " used, " $4 " free"}'
awk '/MemTotal/ {t=$2} /MemAvailable/ {a=$2} END {printf "memory: %.1f of %.1f GB available\n", a/1048576, t/1048576}' /proc/meminfo
echo "load average: $(cut -d' ' -f1-3 /proc/loadavg) on $(nproc) CPUs"
echo "processes running: $(ps -e --no-headers | wc -l)"
```

```text
host: <hostname>
uptime: <uptime>
disk /: 32% used, 29G free
memory: 7.4 of 7.8 GB available
load average: 0.00 0.07 0.08 on 2 CPUs
processes running: <n>
```

(Values come from the machine this course was built on; yours will differ.)

## Common mistakes

- **Resetting passwords without verifying identity.**
- **Adding access without approval.**
- **Treating site-wide network outages as single-user issues.**
- **Reinstalling everything** before basic checks.
- **Not checking the keyboard layout** when passwords "don't work".

## Try it

A remote worker says "nothing works": no email, no intranet, no Teams, but websites like news sites open. Diagnose.

Possible answer: internet works but internal and some cloud resources don't, so suspect the VPN or conditional access: check whether the VPN client is connected (and updated), whether the device is compliant (conditional access may block non-compliant devices from email and Teams), and the user's sign-in status (expired password, MFA). Reconnecting the VPN or re-registering the device usually resolves it; if several remote users report the same, check the VPN gateway and escalate.

## Summary

- Account issues: verify identity, check status and lockout sources, use self-service and approvals.
- Network: work outwards (link, IP, gateway, DNS, service, VPN); email, printing and performance each have standard checks.
- Scope tells you whether it's one device or a service-wide incident; escalate the latter quickly.

## Key terms

- **Account lockout:** Disabling sign-in after repeated failed attempts.
- **APIPA (169.254.x.x):** An address a device gives itself when DHCP fails.
- **DNS:** Translates names into IP addresses.
- **Print spooler:** The service that manages print jobs.
- **Conditional access:** Policies granting access based on user, device and context.
