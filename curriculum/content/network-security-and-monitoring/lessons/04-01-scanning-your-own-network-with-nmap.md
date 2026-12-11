---
title: Scanning your own network with Nmap
module: 4
position: 1
minutes: 25
objectives:
  - Discover live hosts on a network you are authorised to scan
  - Find open ports and service versions with Nmap
  - Interpret open, closed and filtered results
  - Compare scan results with what should be exposed
skills: [network-traffic-analysis]
sources:
  - title: "Nmap Reference Guide"
    url: https://nmap.org/book/man.html
  - title: "Nmap: Port scanning basics"
    url: https://nmap.org/book/man-port-scanning-basics.html
---

## Why this matters

Attackers scan your network to find a way in. Defenders scan their **own** network first, to find what attackers would find: forgotten servers, services listening where they shouldn't, old software. An inventory you haven't checked by scanning is a guess.

**Only scan networks you own or have written permission to scan.** For practice, use your lab, or `scanme.nmap.org`, which the Nmap project provides for testing (lightly: a few scans, not hammering it).

## Finding hosts

```bash
nmap -sn 192.168.56.0/24
```

`-sn` does host discovery only (no port scan): it reports which addresses answer. Output (shortened):

```text
Nmap scan report for 192.168.56.1
Host is up (0.00030s latency).
Nmap scan report for 192.168.56.10
Host is up (0.00052s latency).
Nmap done: 256 IP addresses (2 hosts up) scanned in 2.41 seconds
```

Hosts that block discovery probes can look "down"; `-Pn` skips discovery and scans them anyway.

## Finding ports and services

```bash
sudo nmap -sS -sV 192.168.56.10          # SYN scan of the 1,000 most common TCP ports, with versions
sudo nmap -sS -p- 192.168.56.10          # all 65,535 TCP ports
sudo nmap -sU --top-ports 20 192.168.56.10   # most common UDP ports (slow)
nmap -sT -p 22,80,443 192.168.56.10      # full connect scan, works without root
```

- `-sS` (SYN scan, needs root) sends SYN and reads the reply without completing the handshake (lesson 1.2). Without root, Nmap uses `-sT`.
- `-sV` probes open ports to identify the software and version.
- `-O` guesses the operating system.
- `-oA lab-scan` saves the results in normal, XML and grepable formats, so you can compare scans over time.

Example result (shortened):

```text
PORT     STATE    SERVICE  VERSION
22/tcp   open     ssh      OpenSSH 9.6p1 Ubuntu 3ubuntu13 (Ubuntu Linux; protocol 2.0)
80/tcp   open     http     nginx 1.24.0 (Ubuntu)
5432/tcp filtered postgresql
```

## Reading port states

| State | Meaning |
| --- | --- |
| **open** | Something accepts connections |
| **closed** | Reachable, but nothing listens (RST) |
| **filtered** | No answer or an ICMP "prohibited": a firewall is dropping it |
| **open\|filtered** | Nmap can't tell (common with UDP) |

## From results to action

Compare every open port with what **should** be exposed (your firewall matrix from module 2):

- An unexpected open port → find the service (`ss -tulpn` on the host), then remove it or firewall it.
- An old version → check for known vulnerabilities and patch (lesson 6.2).
- A port that should be open but shows filtered → a firewall rule is wrong.

Scan regularly (for example weekly) and **compare** with the previous results (`ndiff old.xml new.xml`), so new exposures are noticed quickly. Scanning from **outside** (the internet) and from **inside** (each zone) gives different and equally important views.

Nmap's scripting engine (`--script`) can check for specific weaknesses; some scripts are intrusive or can crash fragile devices such as old printers and industrial equipment. Use them only with care and permission.

## Common mistakes

- **Scanning without permission**, including your employer's network without approval.
- **Trusting `-sn`** to find every host: some don't answer pings.
- **Forgetting UDP** and non-default ports.
- **Aggressive scans against fragile devices.**

## Try it

Scan your lab VM from your computer with `sudo nmap -sS -sV -p- VM_IP`. Then compare with your nftables rules from lesson 2.2: does every open or filtered port match what you intended?

Possible answer: with the lesson 2.2 ruleset, ports 80 and 443 show **open** if a web server runs (or **closed** if nothing listens, because the firewall lets the probe through and the host answers RST); SSH shows open only when you scan from the management subnet; every other port shows **filtered**. Any difference points to a rule or service to fix.

## Summary

- Scan only with permission; `scanme.nmap.org` is a legal practice target.
- `-sn` finds hosts; `-sS`/`-sT` find TCP ports; `-sU` UDP; `-sV` versions; `-p-` all ports.
- Open, closed, filtered and open|filtered tell you what the network and firewall do.
- Compare scans with what should be exposed, and repeat them regularly.

## Key terms

- **Host discovery:** Finding which addresses have live hosts.
- **SYN scan:** A scan sending SYN packets without completing connections.
- **Service version detection:** Identifying the software behind an open port.
- **Filtered port:** A port whose probes are blocked by a firewall.
