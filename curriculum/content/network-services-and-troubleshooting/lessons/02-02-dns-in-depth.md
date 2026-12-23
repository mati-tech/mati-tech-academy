---
title: DNS in depth
module: 2
position: 2
minutes: 40
objectives:
  - Explain resolution, caching and TTLs
  - Configure zones and records
  - Troubleshoot DNS with dig
skills: [core-network-services, network-troubleshooting]
sources:
  - title: "RFC 1035: Domain names, implementation and specification"
    url: https://www.rfc-editor.org/rfc/rfc1035
  - title: "ISC BIND 9 Administrator Reference Manual"
    url: https://bind9.readthedocs.io/
  - title: "Unbound documentation"
    url: https://unbound.docs.nlnetlabs.nl/
---

## Why this matters

"It's always DNS" is a joke among administrators because it's so often true. Almost every connection starts with a name lookup, so a broken resolver, a wrong record, a forgotten TTL or an expired domain takes down services that are otherwise perfectly healthy. Understanding how resolution really works, and reading `dig` output fluently, is one of the most valuable troubleshooting skills you can have.

## How resolution works

1. An application asks the OS **stub resolver** (with its own cache) to resolve `portal.example.ru`.
2. The stub sends a query to a **recursive resolver** (office DNS server, ISP resolver, or public resolvers like 1.1.1.1, 8.8.8.8, 77.88.8.8).
3. If not cached, the resolver asks a **root server** → gets referred to the `.ru` **TLD** servers → referred to `example.ru`'s **authoritative** servers → gets the answer.
4. Every answer carries a **TTL** (time to live); resolvers cache it for that long. Failures (NXDOMAIN) are cached too (**negative caching**, by the SOA minimum/negative TTL).

**Split-horizon DNS** gives internal clients different answers than external ones (internal addresses for internal names). **Conditional forwarders** send queries for specific domains (for example the AD domain) to particular servers.

## Records you'll use

| Type | Purpose | Example |
|---|---|---|
| A / AAAA | Name → IPv4 / IPv6 | `portal IN A 10.20.0.15` |
| CNAME | Alias to another name (not at the zone apex) | `www IN CNAME portal.example.ru.` |
| MX | Mail servers for the domain, with priority | `@ IN MX 10 mx1.example.ru.` |
| TXT | Text: SPF, DKIM, DMARC, domain verification | `@ IN TXT "v=spf1 mx -all"` |
| NS | Authoritative servers for a zone | `@ IN NS ns1.example.ru.` |
| SOA | Zone metadata: primary, admin, serial, timers | |
| PTR | Reverse lookup: IP → name | `15.0.20.10.in-addr.arpa. IN PTR portal.example.ru.` |
| SRV | Service location (AD, SIP, XMPP) | `_ldap._tcp.dc._msdcs.corp.example.ru. IN SRV 0 100 389 dc1.corp.example.ru.` |
| CAA | Which CAs may issue certificates | `@ IN CAA 0 issue "letsencrypt.org"` |

A zone file:

```text
$ORIGIN example.ru.
$TTL 3600
@       IN SOA  ns1.example.ru. hostmaster.example.ru. ( 2026122301 7200 900 1209600 300 )
@       IN NS   ns1.example.ru.
@       IN NS   ns2.example.ru.
@       IN MX   10 mx1.example.ru.
@       IN A    203.0.113.10
ns1     IN A    203.0.113.53
ns2     IN A    198.51.100.53
mx1     IN A    203.0.113.25
portal  IN A    203.0.113.15
www     IN CNAME portal
```

The **serial** (often date + counter) must increase with every change or secondary servers won't pick it up; check syntax with `named-checkzone example.ru db.example.ru` before reloading.

## DNS on the wire

DNS messages are compact binary packets. To see exactly what `dig` sends and receives, here is a tiny authoritative server and a client written with only the standard library, talking over UDP on the local machine:

```python
import socket, struct, threading

ZONE = {("portal.example.ru", 1): ("203.0.113.15", 300), ("mx1.example.ru", 1): ("203.0.113.25", 3600)}

def encode_name(name):
    return b"".join(bytes([len(p)]) + p.encode() for p in name.split(".")) + b"\x00"

def decode_name(msg, off):
    labels = []
    while msg[off]:
        if msg[off] & 0xC0 == 0xC0:                                 # compression pointer
            ptr = struct.unpack("!H", msg[off:off + 2])[0] & 0x3FFF
            return ".".join(labels + [decode_name(msg, ptr)[0]]), off + 2
        labels.append(msg[off + 1: off + 1 + msg[off]].decode()); off += 1 + msg[off]
    return ".".join(labels), off + 1

def serve(sock):
    while True:
        q, addr = sock.recvfrom(512)
        qid, flags = struct.unpack("!HH", q[:4])
        name, off = decode_name(q, 12); qtype, qclass = struct.unpack("!HH", q[off:off + 4])
        question = q[12:off + 4]
        if (name, qtype) in ZONE:
            ip, ttl = ZONE[(name, qtype)]
            answer = b"\xc0\x0c" + struct.pack("!HHIH", 1, 1, ttl, 4) + socket.inet_aton(ip)   # name = pointer to question
            sock.sendto(struct.pack("!HHHHHH", qid, 0x8400, 1, 1, 0, 0) + question + answer, addr)   # QR=1, AA=1, RCODE=0
        else:
            sock.sendto(struct.pack("!HHHHHH", qid, 0x8403, 1, 0, 0, 0) + question, addr)          # RCODE=3 NXDOMAIN

server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); server.bind(("127.0.0.1", 15353))
threading.Thread(target=serve, args=(server,), daemon=True).start()

def query(name, qid):
    c = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); c.settimeout(2)
    msg = struct.pack("!HHHHHH", qid, 0x0100, 1, 0, 0, 0) + encode_name(name) + struct.pack("!HH", 1, 1)  # RD=1, type A, class IN
    c.sendto(msg, ("127.0.0.1", 15353)); resp = c.recv(512)
    print(f"query  {len(msg)} bytes: {msg.hex(' ')}")
    rid, flags, qd, an = struct.unpack("!HHHH", resp[:8])
    rcode = {0: "NOERROR", 3: "NXDOMAIN"}[flags & 0xF]
    print(f"answer {len(resp)} bytes, id {rid:#06x}, status {rcode}, authoritative {bool(flags & 0x0400)}, answers {an}")
    if an:
        _, off = decode_name(resp, 12); off += 4
        rname, off = decode_name(resp, off)
        rtype, rclass, ttl, rdlen = struct.unpack("!HHIH", resp[off:off + 10])
        print(f"  {rname}. {ttl} IN A {socket.inet_ntoa(resp[off + 10: off + 14])}")

query("portal.example.ru", 0x1a2b)
query("intranet.example.ru", 0x1a2c)
```

```text
query  35 bytes: 1a 2b 01 00 00 01 00 00 00 00 00 00 06 70 6f 72 74 61 6c 07 65 78 61 6d 70 6c 65 02 72 75 00 00 01 00 01
answer 51 bytes, id 0x1a2b, status NOERROR, authoritative True, answers 1
  portal.example.ru. 300 IN A 203.0.113.15
query  37 bytes: 1a 2c 01 00 00 01 00 00 00 00 00 00 08 69 6e 74 72 61 6e 65 74 07 65 78 61 6d 70 6c 65 02 72 75 00 00 01 00 01
answer 37 bytes, id 0x1a2c, status NXDOMAIN, authoritative True, answers 0
```

The query for `portal.example.ru` is just 35 bytes; the answer reuses the question's name through a **compression pointer** (`c0 0c`). The unknown name returns **NXDOMAIN** with no answers. Real servers add the authority and additional sections, EDNS(0) for larger messages, and DNSSEC signatures.

## Troubleshooting with dig

```bash
dig portal.example.ru                     # via your configured resolver
dig @10.20.0.53 portal.example.ru +short  # ask a specific server
dig portal.example.ru +trace              # follow root → TLD → authoritative yourself
dig example.ru NS / MX / TXT / SOA        # other record types
dig -x 203.0.113.15                       # reverse lookup
dig @ns1.example.ru portal.example.ru +norecurse   # ask the authoritative server directly
```

Read the **status** (NOERROR, NXDOMAIN = name doesn't exist, SERVFAIL = the resolver couldn't get an answer, often DNSSEC or unreachable authoritative servers, REFUSED = server won't answer you), the **flags** (`aa` authoritative, `ra` recursion available), the **TTL** (counting down in a cache), and which **server** answered. Compare answers from the authoritative server, your internal resolver and a public resolver to find where they diverge.

Typical causes: a stale cached record after a change (lower the TTL *before* migrations), a missing record in the internal zone of a split-horizon setup, secondaries not updated (serial not incremented), clients using a different resolver than you think (VPN, DoH in the browser), an expired domain registration, and DNSSEC validation failures after key changes.

## Common mistakes

- **Forgetting to bump the SOA serial.**
- **Long TTLs during a migration**, so the old address lingers for a day.
- **CNAME at the zone apex** (not allowed; use A/AAAA or provider ALIAS features).
- **Only one DNS server**, or both in the same place.
- **Open recursive resolvers** on the internet, abused for amplification attacks.

## Try it

You moved `portal.example.ru` to a new IP an hour ago. Some users reach the new server, others the old one. What's happening and how do you check?

Possible answer: caching: resolvers and clients that cached the old record keep it until its TTL expires (if the TTL was 86400, up to a day). Check the authoritative answer (`dig @ns1.example.ru portal.example.ru +norecurse`), the internal resolvers (`dig @10.20.0.53 portal.example.ru` and look at the remaining TTL), and the clients' caches (`ipconfig /displaydns`, `resolvectl statistics`). Wait for expiry, flush internal resolver caches if needed, keep the old server answering (or redirecting) in the meantime, and lower TTLs a day before future migrations.

## Summary

- Resolution flows from stub to recursive resolver to root, TLD and authoritative servers, with caching governed by TTLs (including negative caching).
- Know the record types (A, AAAA, CNAME, MX, TXT, NS, SOA, PTR, SRV, CAA), zone files and the SOA serial; DNS messages are compact binary packets.
- Troubleshoot with dig: status codes, flags, TTLs and comparing authoritative, internal and public answers.

## Key terms

- **Recursive resolver:** A server that finds answers on behalf of clients.
- **Authoritative server:** A server holding the official records for a zone.
- **TTL:** How long a record may be cached.
- **NXDOMAIN / SERVFAIL:** Name doesn't exist / resolver failed to get an answer.
- **Split-horizon DNS:** Different answers for internal and external clients.
- **SOA serial:** Version number of a zone.
