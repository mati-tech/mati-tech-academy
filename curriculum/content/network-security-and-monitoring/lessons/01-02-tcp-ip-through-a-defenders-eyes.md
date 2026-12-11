---
title: "TCP/IP through a defender's eyes"
module: 1
position: 2
minutes: 25
objectives:
  - Read a connection as source, destination, protocol and ports
  - Recognise the TCP handshake and what scanners do with it
  - List which services are listening on a host
  - Identify risky legacy protocols and their secure replacements
skills: [system-network-defense]
sources:
  - title: "IANA Service Name and Transport Protocol Port Number Registry"
    url: https://www.iana.org/assignments/service-names-port-numbers/service-names-port-numbers.xhtml
  - title: "ss(8) manual page"
    url: https://man7.org/linux/man-pages/man8/ss.8.html
---

## Why this matters

Firewall rules, packet captures and IDS alerts are all written in the language of IP addresses, protocols and ports. This lesson reviews networking basics with one question in mind: **what does this mean for security?**

## A connection in five values

Every TCP or UDP conversation is identified by the **5-tuple**:

```text
source IP     source port   destination IP   destination port   protocol
192.168.1.25  51544         93.184.215.14    443                TCP
```

- The **destination port** usually tells you the service: 443 is HTTPS, 22 SSH, 53 DNS.
- The **source port** of a client is normally a random high number (an ephemeral port).
- Firewalls and logs mostly reason with these five values; flow records (lesson 4.3) are summaries of them.

Ports are a convention, not a guarantee: malware can use port 443 without speaking real HTTPS, and SSH can run on port 2222.

## The TCP handshake

TCP starts with three packets:

1. Client → server: **SYN** ("I want to connect")
2. Server → client: **SYN-ACK** ("OK")
3. Client → server: **ACK**

If nothing listens on the port, the server answers **RST** (reset). If a firewall silently drops the packet, there's no answer at all. Scanners use exactly this: SYN-ACK means **open**, RST means **closed**, silence means **filtered**. Many SYNs to many ports from one address in a short time is a classic scan pattern.

UDP has no handshake, so a UDP "connection" is just packets, which makes UDP easy to spoof and to abuse in **amplification** DoS attacks (small request, big answer sent to a forged victim address, as with open DNS resolvers).

## What is listening on my machine?

Every listening service is a possible way in. On Linux:

```bash
sudo ss -tulpn
```

`-t` TCP, `-u` UDP, `-l` listening, `-p` process, `-n` numbers instead of names. Example output (shortened):

```text
Netid State  Local Address:Port  Process
tcp   LISTEN 0.0.0.0:22          users:(("sshd",pid=812,fd=3))
tcp   LISTEN 127.0.0.1:5432      users:(("postgres",pid=901,fd=6))
udp   UNCONN 0.0.0.0:68          users:(("dhclient",pid=640,fd=6))
```

Read the **local address**: `0.0.0.0` (or `[::]`) means every interface, so other machines can reach it; `127.0.0.1` means only this machine. Here SSH is reachable from the network, PostgreSQL is not. On Windows, `netstat -ano` or `Get-NetTCPConnection -State Listen` in PowerShell does the same.

`ss -tnp` (without `-l`) shows **established** connections: which processes talk to which remote addresses right now. An unknown process connected to an unknown address is worth investigating.

## Risky protocols and their replacements

| Avoid | Problem | Use instead |
| --- | --- | --- |
| Telnet (23) | Everything, including passwords, in clear text | SSH (22) |
| FTP (21) | Clear-text logins and data | SFTP (over SSH) or FTPS |
| HTTP (80) for logins | Clear text, easy to alter | HTTPS (443) |
| SMBv1 | Old, exploited by worms such as WannaCry | SMBv3, never exposed to the internet |
| SNMP v1/v2c | "Community string" sent in clear text | SNMPv3 with authentication and encryption |
| RDP (3389) open to the internet | Constant brute force and exploits | RDP only through a VPN or gateway, with MFA |

## Common mistakes

- **Trusting the port number** to identify the application.
- **Services listening on 0.0.0.0** that only need local access (databases, admin panels).
- **Forgetting UDP** when checking exposure.
- **Leaving legacy protocols enabled** "because something might use them".

## Try it

1. Run `sudo ss -tulpn` on your Linux VM. List each listening service, whether it's reachable from the network, and whether it needs to be.
2. A log shows 1,000 SYN packets from 203.0.113.7 to ports 1–1000 on one server within 5 seconds, with no completed connections. What's happening?

Possible answers: 1. Answers depend on your VM; typically SSH on `0.0.0.0:22` (needed if you administer it remotely) and DHCP client traffic on UDP 68. 2. A port scan (a SYN scan) of that server from 203.0.113.7.

## Summary

- Connections are described by the 5-tuple; ports suggest but don't prove the service.
- SYN, SYN-ACK, ACK opens TCP; RST means closed; silence often means filtered.
- `ss -tulpn` shows what's listening and on which interface.
- Replace clear-text and legacy protocols with secure ones.

## Key terms

- **5-tuple:** Source IP, source port, destination IP, destination port and protocol.
- **Ephemeral port:** A temporary high port used by a client.
- **Three-way handshake:** SYN, SYN-ACK, ACK.
- **Amplification attack:** A DoS using small spoofed requests that trigger large replies.
