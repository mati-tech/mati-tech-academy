---
title: SSRF and file handling
module: 5
position: 1
minutes: 35
objectives:
  - Prevent server-side request forgery
  - Prevent path traversal
  - Handle file uploads safely
skills: [secure-coding-practices]
sources:
  - title: "OWASP Server-Side Request Forgery Prevention Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html
  - title: "OWASP File Upload Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html
  - title: "Python docs: ipaddress"
    url: https://docs.python.org/3/library/ipaddress.html
---

## Why this matters

Features that fetch URLs (link previews, webhooks, "import from URL", PDF generators) and features that handle files (uploads, downloads, exports) let user input reach the server's network and filesystem. Done carelessly, they let attackers read internal services and cloud credentials (**SSRF**), read arbitrary files (**path traversal**), or upload code that the server executes.

## Server-side request forgery

If a link-preview feature fetches any URL the user gives, an attacker can ask for:

- `http://169.254.169.254/latest/meta-data/iam/security-credentials/` (cloud metadata service: temporary cloud keys);
- `http://localhost:6379/` or `http://10.0.3.17:8080/admin` (internal services without authentication);
- `file:///etc/passwd` (other schemes, if the HTTP library supports them).

Defences, in layers:

1. **Allow-list destinations** where possible (only `hooks.partner.example`).
2. Otherwise, allow only `http`/`https`, **resolve the hostname** and reject private, loopback, link-local, multicast and reserved addresses (IPv4 **and** IPv6), then **connect to the IP you checked** (prevents DNS rebinding, where the name resolves differently on the second lookup).
3. **Don't follow redirects** automatically (or re-check each hop).
4. Network-level: send outbound fetches through an egress proxy, block metadata endpoints, require IMDSv2 tokens on AWS.
5. Don't return raw responses or detailed errors to the user.

```python
import ipaddress, socket
from urllib.parse import urlparse

def resolve(host):                                  # stand-in for DNS so the example is deterministic
    fake_dns = {"news.example": ["93.184.216.34"], "rebind.example": ["127.0.0.1"],
                "v6.example": ["::ffff:10.0.0.5"], "metadata.example": ["169.254.169.254"]}
    if host in fake_dns: return fake_dns[host]
    return [ai[4][0] for ai in socket.getaddrinfo(host, None)]

def check_outbound_url(url: str) -> str:
    u = urlparse(url)
    if u.scheme not in ("http", "https"):
        raise ValueError(f"scheme {u.scheme!r} not allowed")
    if not u.hostname:
        raise ValueError("missing host")
    addrs = resolve(u.hostname)
    for a in addrs:
        ip = ipaddress.ip_address(a)
        if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped:
            ip = ip.ipv4_mapped                          # ::ffff:10.0.0.5 is really 10.0.0.5
        if not ip.is_global or ip.is_multicast:
            raise ValueError(f"{u.hostname} resolves to non-public address {ip}")
    return addrs[0]                                      # connect to this IP, sending Host: u.hostname

for url in ["https://news.example/article", "http://169.254.169.254/latest/meta-data/", "file:///etc/passwd",
            "http://rebind.example/", "http://v6.example/", "http://[::1]:8080/admin", "http://2130706433/"]:
    try: print(f"{url:45} -> allowed, connect to {check_outbound_url(url)}")
    except ValueError as e: print(f"{url:45} -> blocked: {e}")
```

```text
https://news.example/article                  -> allowed, connect to 93.184.216.34
http://169.254.169.254/latest/meta-data/      -> blocked: 169.254.169.254 resolves to non-public address 169.254.169.254
file:///etc/passwd                            -> blocked: scheme 'file' not allowed
http://rebind.example/                        -> blocked: rebind.example resolves to non-public address 127.0.0.1
http://v6.example/                            -> blocked: v6.example resolves to non-public address 10.0.0.5
http://[::1]:8080/admin                       -> blocked: ::1 resolves to non-public address ::1
http://2130706433/                            -> blocked: 2130706433 resolves to non-public address 127.0.0.1
```

The last URL uses the decimal form of 127.0.0.1: attackers use alternative IP notations (decimal, octal, IPv6-mapped) that naive string checks miss, which is why we resolve and check real addresses.

## Path traversal

```python
from pathlib import Path
import tempfile, os

base = Path(tempfile.mkdtemp()) / "exports"
base.mkdir()
(base / "report-2026-12.csv").write_text("month,total\n2026-12,180000\n")
(base.parent / "secrets.txt").write_text("db password")

def download_vulnerable(name):
    return (base / name).read_text()

def download(name):
    target = (base / name).resolve()
    if not target.is_relative_to(base.resolve()):
        raise PermissionError(f"{name!r} escapes the export directory")
    return target.read_text()

print("vulnerable:", download_vulnerable("../secrets.txt"))
for name in ["report-2026-12.csv", "../secrets.txt", "/etc/hostname", "..%2fsecrets.txt"]:
    try: print(f"{name!r:24} -> {download(name)!r}")
    except (PermissionError, FileNotFoundError) as e: print(f"{name!r:24} -> refused: {type(e).__name__}")
```

```text
vulnerable: db password
'report-2026-12.csv'     -> 'month,total\n2026-12,180000\n'
'../secrets.txt'         -> refused: PermissionError
'/etc/hostname'          -> refused: PermissionError
'..%2fsecrets.txt'       -> refused: FileNotFoundError
```

Resolve the full path and check it's inside the base directory (`..`, absolute paths and symlinks are all handled by `resolve()`). Better still, don't use user-supplied names at all: look files up by an ID in the database and store them under server-generated names. (`..%2f` is harmless here because nothing decodes it, but if a framework URL-decodes after your check, it wouldn't be: check the final, decoded value.)

## File uploads

- **Limit size** (at the web server and the app) and number of files.
- **Validate type by content**, not by extension or `Content-Type` header: check magic bytes or decode it (open images with an image library and re-encode them, which also strips embedded payloads and metadata).
- Allow-list extensions and **generate new file names** (UUIDs); never use the client's name in paths.
- **Store outside the web root** or in object storage with no execute permission; serve downloads with `Content-Disposition: attachment` and `X-Content-Type-Options: nosniff`, ideally from a separate domain.
- **Scan** for malware where files are shared with others.
- Beware of archives (zip slip: entries named `../../app.py`; zip bombs) and of parsers (XML with external entities, office documents, SVG containing scripts).

## Common mistakes

- **URL fetchers without destination checks**, or checks on the string instead of resolved IPs.
- **Following redirects** to internal addresses.
- **Joining user input into file paths.**
- **Trusting file extensions and Content-Type.**
- **Serving uploads from the application's domain** with inline rendering (stored XSS via HTML or SVG uploads).

## Try it

Your app lets users add a webhook URL that receives event notifications. How do you prevent SSRF?

Possible answer: allow only HTTPS URLs on port 443; resolve the hostname and reject non-public addresses (including IPv6 and mapped forms), connect to the validated IP; re-validate on every delivery (DNS can change); disable redirects; send from a dedicated egress proxy or worker network segment that cannot reach internal services or the metadata endpoint; limit response size and time; don't show response bodies to users; and sign webhook payloads (HMAC) so receivers can verify them.

## Summary

- SSRF turns URL-fetching features into access to internal networks and cloud metadata: allow-list, resolve and check IPs, connect to the checked IP, block redirects and restrict egress.
- Prevent path traversal by resolving paths and checking containment, or by not using user-supplied names.
- Handle uploads with size limits, content-based validation, generated names, isolated storage and safe serving.

## Key terms

- **SSRF:** Server-side request forgery, making a server send requests to attacker-chosen destinations.
- **Metadata service:** A cloud endpoint providing instance credentials and configuration.
- **DNS rebinding:** Changing DNS answers between check and use.
- **Path traversal:** Using `../` or absolute paths to access files outside an intended directory.
- **Zip slip:** Path traversal through archive entry names.
- **Magic bytes:** File signatures identifying real content type.
