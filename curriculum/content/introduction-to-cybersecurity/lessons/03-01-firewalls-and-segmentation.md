---
title: Firewalls and segmentation
module: 3
position: 1
minutes: 30
objectives:
  - Explain how a firewall filters traffic by rules, and the default-deny principle
  - Compare packet-filtering, stateful and application-level firewalls
  - Configure a host firewall on Linux with ufw
  - Explain network segmentation, DMZs and why flat networks are dangerous
skills: [system-network-defense]
sources:
  - title: "Ubuntu Server documentation: Firewall (ufw)"
    url: https://ubuntu.com/server/docs/how-to/security/firewalls/
  - title: "NIST SP 800-41 Rev. 1: Guidelines on Firewalls and Firewall Policy"
    url: https://csrc.nist.gov/pubs/sp/800/41/r1/final
  - title: "CISA: Layering Network Security Through Segmentation"
    url: https://www.cisa.gov/resources-tools/resources/layering-network-security-through-segmentation-infographic
---

## Why this matters

Every service listening on a network port is a door. Automated scanners knock on every door of every internet-connected machine, all day. A **firewall** decides which doors may be opened, from where; **segmentation** makes sure that when an attacker gets through one door, they're in one small room rather than the whole building. Together they turn "one compromised laptop" from a disaster into a contained incident.

## How a firewall decides

A firewall checks each connection against a list of **rules**, using the details you met in the Networking course: source and destination IP address, protocol (TCP, UDP), and port.

| # | Action | From | To | Port | Meaning |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Anywhere | Web server | TCP 443 | Anyone may visit the website over HTTPS |
| 2 | Allow | Office network 10.20.0.0/24 | Web server | TCP 22 | Only the office may use SSH |
| 3 | Deny | Anywhere | Anywhere | Any | Everything else is blocked |

Rules are checked from the top; the first match wins. The last rule shows the most important principle: **default deny**. Block everything, then allow only what's needed. The opposite ("allow everything, block what's known to be bad") always misses something.

Firewalls filter both directions. **Inbound** rules protect your services. **Outbound** rules (often more relaxed) can stop malware from calling home or a compromised server from attacking others.

## Kinds of firewall

| Kind | Looks at | Notes |
| --- | --- | --- |
| Packet filter | Each packet's addresses and ports, alone | Simple and fast, but has no memory |
| **Stateful** firewall | Connections: remembers what was started from inside | Automatically allows replies to connections you opened; the standard today |
| Application-level / next-generation firewall | The content of traffic, such as HTTP requests or which app is used | Can block particular websites or attack patterns; more processing |
| Web application firewall (WAF) | HTTP requests to one web app | Filters attacks like SQL injection; a useful extra layer, not a fix for vulnerable code |

Where firewalls live:

- **Network firewalls**, at the edge of a network (your home router has a simple one).
- **Host firewalls**, on each computer: Windows Defender Firewall, macOS's firewall, `ufw` or `nftables` on Linux.
- **Cloud firewalls**, such as "security groups" in AWS or firewall rules in other clouds, around each virtual server.

Use more than one layer: a host firewall still protects a laptop on café Wi-Fi.

## A host firewall on Linux: ufw

Ubuntu includes **ufw** ("uncomplicated firewall"), a friendly front end to the kernel's packet filter. On a server you reach by SSH, the order matters:

```bash
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow OpenSSH
sudo ufw allow 443/tcp
sudo ufw enable
sudo ufw status verbose
```

1. Default deny for incoming connections, allow outgoing ones.
2. Allow SSH **before** enabling the firewall, or you'll lock yourself out of a remote server.
3. Allow the services you actually run, here HTTPS.
4. Turn it on and check the rules.

More useful commands:

| Command | Effect |
| --- | --- |
| `sudo ufw allow from 10.20.0.0/24 to any port 22 proto tcp` | SSH only from the office network |
| `sudo ufw limit OpenSSH` | Allow SSH but block an address that makes too many connection attempts in a short time |
| `sudo ufw status numbered` | Show rules with numbers |
| `sudo ufw delete 3` | Delete rule 3 |
| `sudo ss -tulpn` | See which programs are actually listening on which ports (Linux course) |

> [!TIP]
> The best rule is a service that isn't running. Before writing firewall rules, check with `ss -tulpn` what's listening, and uninstall or stop what you don't need (next lesson).

## Segmentation: don't build one big room

In a **flat network**, every device can reach every other device. One infected laptop can then scan and attack the file server, the printers, the payroll system and the cameras. **Segmentation** splits the network into zones, with firewall rules controlling traffic between them, using the VLANs and subnets from the Networking course.

```text
             Internet
                 │
          [ Edge firewall ]
           │            │
     ┌─────┴────┐  ┌────┴─────────────┐
     │   DMZ    │  │ Internal firewall│
     │ web, mail│  └──┬──────┬─────┬──┘
     └──────────┘     │      │     │
                   Staff  Servers  Guests / IoT
```

- The **DMZ** (demilitarised zone) holds the servers the internet must reach. If one is compromised, the attacker still faces a firewall before the internal network.
- **Staff**, **servers**, and **guest Wi-Fi and devices** (cameras, printers) are separate; guests reach only the internet.
- Rules between zones follow default deny: for example, staff may reach the file server on its file-sharing port, and nothing else.

The idea taken further is **zero trust**: don't trust anything just because it's "inside the network"; authenticate and authorise every connection.

## Try it

1. On a Linux VM, run `sudo ss -tulpn` and list what's listening. Then set up ufw as above and check `sudo ufw status verbose`.
2. From another machine, try to connect to a port you didn't allow (for example with `nc -zv <vm-address> 8080` after starting `python3 -m http.server 8080` on the VM). What happens? Then allow it and try again.
3. Write firewall rules (in a table) for a small office: a public website, staff who use the internet and an internal file server, and a guest Wi-Fi.
4. Explain why a hospital should put its networked medical devices in their own segment.

## Summary

- Firewalls allow or deny connections by address, protocol and port; rules are checked top-down, and the default should be deny.
- Stateful firewalls track connections; application firewalls and WAFs look at content.
- Use host, network and cloud firewalls in layers; on Ubuntu, `ufw` sets up a host firewall (allow SSH before enabling!).
- Segmentation with VLANs, subnets and a DMZ limits how far an attacker can move; zero trust checks every connection.

## Key terms

- **Firewall:** A system that allows or blocks network traffic according to rules.
- **Default deny:** Blocking all traffic except what is explicitly allowed.
- **Stateful firewall:** A firewall that tracks connections and allows their replies.
- **Segmentation:** Dividing a network into zones with controlled traffic between them.
- **DMZ:** A network zone for internet-facing servers, separated from the internal network.
- **Zero trust:** An approach that verifies every connection instead of trusting the internal network.
