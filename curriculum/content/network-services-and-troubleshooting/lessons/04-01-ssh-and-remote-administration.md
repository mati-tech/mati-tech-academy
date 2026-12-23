---
title: SSH and remote administration
module: 4
position: 1
minutes: 35
objectives:
  - Use key-based SSH securely
  - Use tunnels and jump hosts
  - Harden SSH servers
skills: [core-network-services]
sources:
  - title: "OpenSSH manual pages (ssh, sshd_config, ssh_config)"
    url: https://www.openssh.com/manual.html
  - title: "Mozilla: OpenSSH security guidelines"
    url: https://infosec.mozilla.org/guidelines/openssh
  - title: "Wikipedia: Secure Shell"
    url: https://en.wikipedia.org/wiki/Secure_Shell
---

## Why this matters

SSH is how administrators reach Linux servers, network devices and, increasingly, Windows (OpenSSH is built in). It's also one of the most attacked services on the internet: any server with port 22 open sees password-guessing attempts within minutes. Used well, with keys, jump hosts and hardened configuration, SSH is both convenient and very secure.

## Keys, not passwords

- Generate a key pair: `ssh-keygen -t ed25519 -C "olga@laptop"`; protect the private key with a passphrase and an **agent** (`ssh-agent`, or keys on a hardware token like a YubiKey with `-t ed25519-sk`).
- Put the public key in the server's `~/.ssh/authorized_keys` (`ssh-copy-id user@server`), or manage keys centrally (configuration management, or **SSH certificates** signed by an internal SSH CA with short lifetimes).
- On first connection the client shows the **server's host key fingerprint**; verify it (from documentation or the console) instead of typing "yes" blindly. Later warnings that the host key changed may mean a rebuilt server or a man-in-the-middle.

Fingerprints are a hash of the public key, which you can compute yourself:

```python
import base64, hashlib
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization

private = Ed25519PrivateKey.generate()
public_line = private.public_key().public_bytes(serialization.Encoding.OpenSSH, serialization.PublicFormat.OpenSSH).decode()
key_type, key_b64 = public_line.split()
blob = base64.b64decode(key_b64)
fingerprint = base64.b64encode(hashlib.sha256(blob).digest()).decode().rstrip("=")
print("public key line starts with:", key_type, key_b64[:24] + "...")
print("key blob length:", len(blob), "bytes")
print("fingerprint format: SHA256:" + "x" * len(fingerprint), f"({len(fingerprint)} characters, same format as ssh-keygen -lf)")
```

```text
public key line starts with: ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAA...
key blob length: 51 bytes
fingerprint format: SHA256:xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx (43 characters, same format as ssh-keygen -lf)
```

(The actual characters are replaced because the key is random each run.) `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub` on the server prints the fingerprint to compare.

## Client configuration, jump hosts and tunnels

`~/.ssh/config` saves typing and enforces good habits:

```text
Host bastion
    HostName bastion.example.ru
    User olga
    IdentityFile ~/.ssh/id_ed25519

Host db-* app-*
    ProxyJump bastion          # reach internal servers through the jump host
    User olga

Host *
    ServerAliveInterval 30
    HashKnownHosts yes
```

- **Jump host / bastion**: one hardened, monitored entry point; internal servers accept SSH only from it. `ssh -J bastion app-01` does the same ad hoc.
- **Local port forwarding**: `ssh -L 15432:db-01:5432 bastion` makes the internal database reachable at localhost:15432 for your tools.
- **Remote forwarding** (`-R`) and **dynamic SOCKS** (`-D`) exist too; they can bypass network controls, so many organisations restrict them on bastions (`AllowTcpForwarding`).
- **File transfer**: `scp`, `sftp`, `rsync -e ssh`.

## Hardening the server

```text
# /etc/ssh/sshd_config.d/10-hardening.conf
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
PubkeyAuthentication yes
AllowGroups ssh-admins
MaxAuthTries 3
LoginGraceTime 20
X11Forwarding no
AllowTcpForwarding no      # allow only where needed
ClientAliveInterval 300
```

Check with `sshd -t` before restarting (keep your current session open while testing a new one). Add rate limiting or **fail2ban**, restrict source addresses with the firewall, log to a central system (lesson 5.2), and consider MFA or SSH certificates for privileged access. Keep OpenSSH updated: vulnerabilities such as "regreSSHion" (CVE-2024-6387) affected internet-facing servers.

## Troubleshooting

- `ssh -v` (or `-vvv`) shows each step: connection, host key, offered keys, which authentication methods the server accepts.
- **Connection refused / timed out**: service not running, wrong port, firewall (lesson 1.2).
- **Permission denied (publickey)**: wrong key offered, key not in `authorized_keys`, wrong user, **file permissions** too open (`~/.ssh` must be 700 and `authorized_keys` 600; the home directory must not be group-writable), user not in `AllowGroups`. The server log (`journalctl -u ssh` or `/var/log/auth.log`) says which.
- **Host key verification failed**: server rebuilt (update `known_hosts` after verifying) or interception.
- **Slow login**: reverse DNS lookups (`UseDNS no`), GSSAPI attempts, slow PAM modules.

## Common mistakes

- **Password authentication open to the internet.**
- **Private keys without passphrases** copied between machines.
- **Accepting changed host keys** without checking.
- **Shared accounts** ("admin") so logs can't show who did what.
- **Unrestricted forwarding** on bastions.

## Try it

A new engineer gets "Permission denied (publickey)" connecting to `app-03` through the bastion, while colleagues connect fine. How do you troubleshoot?

Possible answer: run `ssh -vvv app-03` to see whether the bastion hop succeeds and which key is offered to app-03; check that his public key is deployed to app-03 (and the bastion) for the right user, that he's in the `ssh-admins` group on app-03, and that permissions on his `~/.ssh` and `authorized_keys` there are correct; read app-03's auth log for the exact reason; if keys are deployed by configuration management, check that his key was added to the right inventory and the run succeeded.

## Summary

- Use key-based SSH (Ed25519, passphrases, agents or hardware keys), verify host key fingerprints, and manage keys centrally or with SSH certificates.
- Use client config, jump hosts and port forwarding deliberately; restrict forwarding where it bypasses controls.
- Harden sshd (no passwords, no root, allowed groups, limits), monitor and patch it, and troubleshoot with ssh -v and server logs.

## Key terms

- **SSH key pair:** Private and public keys used for authentication.
- **Host key fingerprint:** A hash identifying a server's key.
- **Jump host / bastion:** A controlled entry point to internal servers.
- **Port forwarding:** Tunnelling a TCP port through SSH.
- **authorized_keys:** The file listing public keys allowed to log in.
- **SSH certificate:** A key signed by an SSH CA, with validity and principals.
