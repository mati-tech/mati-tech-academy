---
title: TLS and certificates
module: 3
position: 1
minutes: 25
objectives:
  - Explain what TLS protects and how certificates prove identity
  - Inspect a server's certificate chain and TLS version from the command line
  - Recognise weak TLS configurations
  - Plan certificate renewal before certificates expire
skills: [system-network-defense]
sources:
  - title: "Mozilla: Server Side TLS guidelines"
    url: https://wiki.mozilla.org/Security/Server_Side_TLS
  - title: "Let's Encrypt: How it works"
    url: https://letsencrypt.org/how-it-works/
  - title: "OpenSSL documentation: s_client"
    url: https://docs.openssl.org/master/man1/openssl-s_client/
---

## Why this matters

TLS (the "S" in HTTPS) protects most traffic on the internet: web, email, APIs, VPNs. When it's set up well, an eavesdropper on the café Wi-Fi sees only which server you talk to, not what you send. When it's broken (expired certificates, old versions, users trained to click through warnings), attackers can read or change traffic. Expired certificates are also one of the most common causes of outages.

## What TLS gives you

- **Encryption:** confidentiality of the data.
- **Integrity:** changes in transit are detected.
- **Authentication:** the server proves it is who it claims to be, using a **certificate**. (Clients can also use certificates; that's **mutual TLS**, common between services.)

TLS does **not** hide the server's IP address, and the server name is usually visible during the handshake. It also doesn't make a malicious website safe: phishing sites have valid certificates too.

## Certificates and chains

A certificate binds a **public key** to names (for example `shop.example.com`) and is signed by a **certificate authority (CA)**. Browsers and operating systems trust a set of **root CAs**. A typical chain:

```text
shop.example.com  (leaf certificate, signed by)
  → Intermediate CA (signed by)
    → Root CA (in the trust store)
```

The server must send the leaf **and the intermediate**; a missing intermediate is a common misconfiguration that works in some browsers and fails in other clients.

Certificates expire. Public certificates have become steadily shorter-lived: Let's Encrypt issues 90-day certificates, and the CA/Browser Forum has agreed to reduce the maximum lifetime in steps (200 days from March 2026, down to 47 days by 2029). Manual renewal won't keep up: **automate** it with ACME clients such as Certbot, or your platform's built-in certificates, and **monitor** expiry dates.

## Inspecting a server

```bash
openssl s_client -connect example.com:443 -servername example.com </dev/null
```

Look for:

- `Certificate chain`: the leaf and intermediate certificates sent by the server;
- `Verify return code: 0 (ok)`: the chain is trusted;
- `Protocol` and `Cipher`: for example `TLSv1.3` and an AEAD cipher.

Show just the names and dates:

```bash
openssl s_client -connect example.com:443 -servername example.com </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates
```

`curl -vI https://example.com` shows similar details plus HTTP headers. Online scanners such as SSL Labs' server test give a full report for public sites.

## A good configuration

Follow a maintained guide such as Mozilla's Server Side TLS ("intermediate" profile for general use):

- **TLS 1.2 and 1.3 only.** SSL 3, TLS 1.0 and 1.1 are deprecated.
- **Modern cipher suites** with forward secrecy; no RC4, 3DES or export ciphers.
- **Redirect HTTP to HTTPS** and send **HSTS** (`Strict-Transport-Security: max-age=31536000`) so browsers refuse plain HTTP for your site.
- **Protect private keys:** readable only by the service, never in Git or tickets.

## TLS inspection

Some organisations decrypt outgoing HTTPS at a proxy to inspect it, by installing their own CA on company devices. It helps detection but creates privacy and security risks (the proxy becomes a high-value target), so it must be done deliberately and transparently, with exceptions for sensitive categories such as banking and health.

## Common mistakes

- **Expired certificates** because renewal was manual.
- **Missing intermediate certificates.**
- **Self-signed certificates in production**, which train users to ignore warnings.
- **Disabling certificate verification** in scripts (`curl -k`, `verify=False`) and forgetting it there.

## Try it

1. Run the `openssl ... | openssl x509 -noout -subject -issuer -dates` command against a site you use. Who issued its certificate, and when does it expire?
2. A Python script uses `requests.get(url, verify=False)` "because of a certificate error". What's the risk, and what's the proper fix?

Possible answers: 1. Answers vary (for example issued by Let's Encrypt or another CA, expiring within months). 2. Anyone in the network path can impersonate the server; fix the server's certificate chain, or point `verify` at the correct internal CA bundle.

## Summary

- TLS gives encryption, integrity and server authentication via CA-signed certificates.
- Servers must send the full chain; certificates expire, so automate renewal and monitor.
- Inspect with `openssl s_client` and `curl -v`; use TLS 1.2/1.3, modern ciphers and HSTS.
- Never disable certificate verification as a "fix".

## Key terms

- **TLS:** Transport Layer Security, the protocol behind HTTPS.
- **Certificate authority (CA):** An organisation trusted to sign certificates.
- **Certificate chain:** Leaf, intermediate and root certificates linking a site to a trusted root.
- **ACME:** The protocol used for automatic certificate issuance and renewal.
- **HSTS:** A header telling browsers to use only HTTPS for a site.
