---
title: Building a safe lab
module: 1
position: 3
minutes: 35
objectives:
  - Isolate a practice network
  - Choose vulnerable targets
  - Snapshot and reset safely
skills: [pentest-planning]
sources:
  - title: "OWASP Juice Shop"
    url: https://owasp.org/www-project-juice-shop/
  - title: "VirtualBox manual: Virtual networking"
    url: https://www.virtualbox.org/manual/ch06.html
  - title: "Vulnhub: vulnerable virtual machines for practice"
    url: https://www.vulnhub.com/
---

## Why this matters

Skills come from practice, and the only legal place to practise attacks is a lab you own or a platform that invites you (Hack The Box, TryHackMe, PortSwigger Web Security Academy). A well-built lab is **isolated** (attacks and deliberately vulnerable machines can't reach your home or office network or the internet), **resettable** (snapshots restore a clean state in seconds) and **realistic** enough to learn from.

## Lab design

```text
          Host computer (your laptop or a Proxmox server)
 ┌───────────────────────────────────────────────────────────┐
 │  Kali VM ──┐                                               │
 │            ├── internal network "pentest-lab" 10.66.0.0/24 │
 │  Target VMs┘   (no route to the host LAN or the internet)  │
 │  Metasploitable, DVWA, Juice Shop, a Windows AD lab        │
 └───────────────────────────────────────────────────────────┘
```

- Use a **host-only** or **internal** network in VirtualBox/VMware/Proxmox, not bridged networking, for vulnerable targets.
- Give the lab its **own address range** that doesn't overlap your real networks.
- If the attacker VM needs updates, give it a second NAT adapter temporarily, never the targets.
- **Snapshot** every VM in a clean state; restore after each exercise.
- Keep real credentials, password managers and work files **off** lab VMs.

Good targets: OWASP Juice Shop and DVWA (web), Metasploitable 2/3 (services), VulnHub machines, a small Active Directory lab built from Windows Server evaluation images (for example the GOAD project), and your own deliberately vulnerable apps.

## Checking the lab network plan

Overlapping address ranges are a common way labs leak: the same subnet on the lab and the home router means traffic can end up in the wrong place. The example checks a lab plan against real networks and flags overlaps:

```python
import ipaddress
real = {"home Wi-Fi": "192.168.1.0/24", "office VPN": "10.0.0.0/16", "docker default": "172.17.0.0/16"}
lab_plans = {"plan A": "192.168.1.0/24", "plan B": "10.0.64.0/24", "plan C": "10.66.0.0/24"}
for plan, net in lab_plans.items():
    n = ipaddress.ip_network(net)
    clashes = [name for name, r in real.items() if n.overlaps(ipaddress.ip_network(r))]
    print(f"{plan}: {net:16} {'overlaps ' + ', '.join(clashes) if clashes else 'no overlap - OK'}")
lab = ipaddress.ip_network("10.66.0.0/24")
hosts = list(lab.hosts())
assign = {"kali (attacker)": hosts[9], "metasploitable": hosts[19], "juice-shop": hosts[20], "dc01 (AD lab)": hosts[29]}
for name, ip in assign.items(): print(f"  {name:18} {ip}")
```

```text
plan A: 192.168.1.0/24   overlaps home Wi-Fi
plan B: 10.0.64.0/24     overlaps office VPN
plan C: 10.66.0.0/24     no overlap - OK
  kali (attacker)    10.66.0.10
  metasploitable     10.66.0.20
  juice-shop         10.66.0.21
  dc01 (AD lab)      10.66.0.30
```

Plan A collides with the home network; plan B sits inside the office VPN's 10.0.0.0/16; plan C is clear. Also verify isolation from inside a target VM: `ping` your host's LAN gateway and a public address should both fail.

## Safety habits

- Treat lab targets as hostile: don't open their files on your host.
- Shut down vulnerable VMs when not in use.
- Don't expose lab services with port forwarding.
- Keep notes and a lab journal: commands, results and what you learned (excellent practice for reports).

## Common mistakes

- **Bridged networking** for vulnerable VMs.
- **Overlapping subnets** with real networks.
- **No snapshots**, so a broken VM means rebuilding.
- **Using lab VMs for daily work.**
- **Practising on "random" internet hosts.**

## Try it

Design a lab on a laptop with 16 GB RAM for learning web and Linux attacks. List the VMs, network settings and safety checks.

Possible answer: Kali (4 GB RAM) on an internal network 10.66.0.0/24 plus a NAT adapter switched off except for updates; Metasploitable 2 (512 MB) and a Docker-based Juice Shop and DVWA on an Ubuntu VM (2 GB) on the internal network only; snapshots of all VMs when clean; checks: from the targets, pings to the home router and 8.8.8.8 fail; no port forwarding; lab address range doesn't overlap home or VPN networks.

## Summary

- Practise only in your own isolated lab or on platforms that invite you.
- Use internal or host-only networks, non-overlapping ranges, snapshots and no real data in the lab.
- Choose targets such as Juice Shop, DVWA, Metasploitable, VulnHub and a small AD lab, and keep a lab journal.

## Key terms

- **Host-only / internal network:** Virtual networks isolated from the physical network.
- **Bridged networking:** Connecting a VM directly to the physical network.
- **Snapshot:** A saved VM state to restore later.
- **Deliberately vulnerable application:** Software built with flaws for practice.
- **Lab journal:** Notes recording what was done and learned.
