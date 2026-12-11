---
title: "Secure remote access: SSH and VPNs"
module: 2
position: 3
minutes: 30
objectives:
  - Log in with SSH keys and disable password and root logins
  - Limit and monitor SSH access
  - Explain site-to-site and remote-access VPNs
  - Configure a basic WireGuard tunnel
skills: [firewall-configuration, system-network-defense]
sources:
  - title: "OpenSSH manual: sshd_config"
    url: https://man.openbsd.org/sshd_config
  - title: "WireGuard: Quick start"
    url: https://www.wireguard.com/quickstart/
  - title: "CISA: Remote access guidance (VPN)"
    url: https://www.cisa.gov/resources-tools/resources/selecting-and-hardening-remote-access-vpn-solutions
---

## Why this matters

Remote access is how administrators and staff reach systems, and therefore exactly what attackers try first. Any SSH server on the internet sees password-guessing attempts within minutes of going online, and exploited VPN appliances have been behind many major breaches. Secure remote access means strong authentication, minimal exposure and good logs.

## SSH with keys

Create a key pair on **your** computer and copy the public key to the server:

```bash
ssh-keygen -t ed25519 -C "mati@laptop"     # protect it with a passphrase
ssh-copy-id admin@10.10.70.10
ssh admin@10.10.70.10                        # should log in with the key
```

The **private key** (`~/.ssh/id_ed25519`) never leaves your computer; the **public key** goes into the server's `~/.ssh/authorized_keys`. Keys can't be guessed like passwords.

## Hardening the SSH server

Once key login works, edit `/etc/ssh/sshd_config` (or add a file in `/etc/ssh/sshd_config.d/`):

```text
PermitRootLogin no
PasswordAuthentication no
KbdInteractiveAuthentication no
PubkeyAuthentication yes
AllowUsers admin deploy
MaxAuthTries 3
LoginGraceTime 30
X11Forwarding no
```

Check and apply, **keeping your current session open** until a new login works:

```bash
sudo sshd -t                      # syntax check; no output means OK
sudo systemctl reload ssh         # "sshd" on RHEL-family systems
```

Then:

- **Limit who can reach port 22** with the firewall (management subnet or VPN only), which is far better than moving SSH to another port.
- Add **multi-factor authentication** for sensitive servers (for example hardware security keys with `ed25519-sk` keys, or a PAM module).
- Use **fail2ban** or similar to block addresses after repeated failures if SSH must face the internet.
- **Watch the logs:** `journalctl -u ssh` (or `/var/log/auth.log` on Debian/Ubuntu, `/var/log/secure` on RHEL). "Failed password" or "Invalid user" lines from many addresses mean you're being guessed at.
- Remove keys of people who leave, and review `authorized_keys` files.

## VPNs

A **VPN** creates an encrypted tunnel across an untrusted network:

- **Remote-access VPN:** a laptop connects to the company network from anywhere.
- **Site-to-site VPN:** two offices (or an office and a cloud network) are joined permanently.

Common technologies are **IPsec**, **TLS-based VPNs** (OpenVPN and many commercial products) and **WireGuard**. Whatever you use: keep the VPN gateway patched (these appliances are high-value targets), require MFA, give each user access only to the zones they need, and log connections.

## WireGuard in brief

WireGuard is small, fast and built into the Linux kernel. Each side has a key pair:

```bash
wg genkey | tee server.key | wg pubkey > server.pub
```

Server `/etc/wireguard/wg0.conf`:

```text
[Interface]
Address = 10.200.0.1/24
ListenPort = 51820
PrivateKey = <contents of server.key>

[Peer]
PublicKey = <laptop's public key>
AllowedIPs = 10.200.0.2/32
```

Laptop `wg0.conf`:

```text
[Interface]
Address = 10.200.0.2/24
PrivateKey = <laptop's private key>

[Peer]
PublicKey = <contents of server.pub>
Endpoint = vpn.example.com:51820
AllowedIPs = 10.200.0.0/24, 10.10.99.0/24
```

Start with `sudo wg-quick up wg0` and check with `sudo wg show`. `AllowedIPs` on the laptop says which networks go **through** the tunnel (here: the VPN subnet and the management zone). Open UDP 51820 on the server's firewall, and let the server route to the management zone only (IP forwarding plus forward rules). Private keys must stay private; never paste them in chats or tickets.

Rules in your country or organisation may restrict which VPN services or protocols may be used; follow them, and use the remote access your employer provides.

## Common mistakes

- **Disabling passwords before testing key login**, and locking yourself out.
- **SSH and RDP open to the whole internet** without need.
- **Sharing one key or account** between several admins: you can't tell who did what or revoke one person.
- **An unpatched VPN appliance**, which turns the front door into the entry point.

## Try it

1. On your lab VM, set up key login, then disable passwords and root login. Show that a password login is refused (`ssh -o PubkeyAuthentication=no admin@VM`).
2. Search the SSH log for failed logins: `journalctl -u ssh | grep -E "Failed|Invalid"`. What do you see?

Possible answers: 1. The refused login shows `Permission denied (publickey)`. 2. On a lab VM, probably only your own test; on an internet-facing server, many attempts with common usernames like `root`, `admin` or `test`.

## Summary

- Use ed25519 keys with passphrases; disable password and root logins after testing.
- Restrict port 22 with the firewall, add MFA where it matters, and watch the logs.
- VPNs join sites or let users in through an encrypted tunnel; patch, MFA, least privilege.
- WireGuard: key pairs, `[Interface]` and `[Peer]`, `AllowedIPs` controls what goes through the tunnel.

## Key terms

- **SSH key pair:** A private key kept by the user and a public key placed on servers.
- **sshd_config:** The SSH server's configuration file.
- **Remote-access VPN:** A VPN connecting individual users to a network.
- **Site-to-site VPN:** A VPN joining two networks.
- **WireGuard:** A modern, lightweight VPN protocol.
