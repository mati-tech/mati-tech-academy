---
title: Host firewalls with nftables and ufw
module: 2
position: 2
minutes: 30
objectives:
  - Write and load an nftables ruleset with a default-deny input policy
  - Manage a host firewall quickly with ufw
  - Check Windows Defender Firewall from PowerShell
  - Test a firewall from another machine
skills: [firewall-configuration]
sources:
  - title: "nftables wiki: Quick reference"
    url: https://wiki.nftables.org/wiki-nftables/index.php/Quick_reference-nftables_in_10_minutes
  - title: "Ubuntu Server documentation: Firewall (ufw)"
    url: https://documentation.ubuntu.com/server/how-to/security/firewalls/
  - title: "Microsoft Learn: Windows Firewall"
    url: https://learn.microsoft.com/en-us/windows/security/operating-system-security/network-security/windows-firewall/
---

## Why this matters

Network firewalls protect zones; **host firewalls** protect each machine, even from neighbours in the same zone. They're the last filter before a service and a key part of micro-segmentation. On Linux, the modern packet filter is **nftables** (it replaced iptables; on most current distributions the `iptables` command is itself a compatibility layer on top of nftables). Ubuntu adds **ufw**, a simpler front end.

Do these exercises on a lab VM with console access, so a mistake can't lock you out.

## nftables

A ruleset for a web server, saved as `/etc/nftables.conf`:

```text
#!/usr/sbin/nft -f
flush ruleset

table inet filter {
  chain input {
    type filter hook input priority 0; policy drop;

    ct state established,related accept
    ct state invalid drop
    iif "lo" accept

    ip protocol icmp icmp type echo-request limit rate 5/second accept
    meta l4proto ipv6-icmp accept

    tcp dport 22 ip saddr 10.10.99.0/24 accept comment "SSH from management"
    tcp dport { 80, 443 } accept comment "website"

    limit rate 10/minute log prefix "nft-drop: "
  }

  chain forward {
    type filter hook forward priority 0; policy drop;
  }

  chain output {
    type filter hook output priority 0; policy accept;
  }
}
```

- `table inet filter` handles IPv4 **and** IPv6 together (`inet` family). Forgetting IPv6 is a common hole.
- `policy drop` on `input` is default deny; `forward` drop because this host isn't a router.
- `ct state established,related accept` is the stateful part.
- ICMPv6 is accepted because IPv6 needs it to work (neighbour discovery); IPv4 ping is rate-limited.
- The last rule logs a limited number of dropped packets (visible with `journalctl -k`); then the policy drops them.

Load and inspect:

```bash
sudo nft -c -f /etc/nftables.conf    # check syntax only
sudo nft -f /etc/nftables.conf       # load
sudo nft list ruleset                # show what's active
sudo systemctl enable --now nftables # load at boot (Debian/Ubuntu service name)
```

## ufw

On Ubuntu, ufw writes the rules for you:

```bash
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow from 10.10.99.0/24 to any port 22 proto tcp
sudo ufw allow 80,443/tcp
sudo ufw logging on
sudo ufw enable
sudo ufw status verbose
sudo ufw status numbered      # then: sudo ufw delete 3
```

Add the SSH rule **before** `ufw enable` when working remotely. Use either ufw or hand-written nftables rules on a host, not both, or they'll fight. Note that Docker adds its own rules for published ports, which can bypass ufw; bind container ports to `127.0.0.1` or filter in the `DOCKER-USER` chain.

## Windows Defender Firewall

Windows has a stateful host firewall with three profiles: **Domain**, **Private** and **Public**. In PowerShell (as administrator):

```powershell
Get-NetFirewallProfile | Select-Object Name, Enabled, DefaultInboundAction
New-NetFirewallRule -DisplayName "SSH from management" -Direction Inbound `
  -Protocol TCP -LocalPort 22 -RemoteAddress 10.10.99.0/24 -Action Allow
Get-NetFirewallRule -Enabled True -Direction Inbound | Select-Object DisplayName, Profile
```

In companies, host firewall rules are normally set centrally with Group Policy or Intune.

## Testing

A rule isn't done until it's tested **from another machine**:

```bash
nc -zv 10.10.70.10 443     # should succeed
nc -zv 10.10.70.10 5432    # should time out (filtered)
nmap -Pn -p 22,80,443,5432 10.10.70.10
```

Test from both an allowed and a disallowed source, and check the log for the dropped attempts.

## Common mistakes

- **IPv4-only rules** while the host also has IPv6 addresses.
- **Locking yourself out** remotely. Allow SSH first; on remote servers, schedule an automatic rollback while testing.
- **Mixing ufw and raw nftables rules.**
- **Rules that aren't saved** and vanish at reboot.

## Try it

Write an nftables `input` chain for a database server: default drop, stateful, loopback, PostgreSQL (5432/tcp) only from 10.10.70.10, SSH only from 10.10.99.0/24.

Possible answer:

```text
chain input {
  type filter hook input priority 0; policy drop;
  ct state established,related accept
  ct state invalid drop
  iif "lo" accept
  meta l4proto ipv6-icmp accept
  tcp dport 5432 ip saddr 10.10.70.10 accept
  tcp dport 22 ip saddr 10.10.99.0/24 accept
}
```

## Summary

- nftables with an `inet` table filters IPv4 and IPv6; use `policy drop`, stateful rules, loopback and needed ICMP.
- `nft -c -f` checks, `nft -f` loads, `nft list ruleset` shows.
- ufw gives quick default-deny host firewalls on Ubuntu; Windows Defender Firewall is managed per profile.
- Always test from another machine, from allowed and disallowed sources.

## Key terms

- **nftables:** The Linux kernel's packet filtering framework and its `nft` tool.
- **Chain:** A list of rules attached to a hook such as input or forward.
- **ufw:** "Uncomplicated Firewall", a front end for Linux firewall rules.
- **Firewall profile (Windows):** A rule set applied depending on the network type.
