---
title: How network services fit together
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Trace what happens when a user opens a website
  - Map services to layers and ports
  - Identify dependencies between services
skills: [network-troubleshooting, core-network-services]
sources:
  - title: "IANA Service Name and Transport Protocol Port Number Registry"
    url: https://www.iana.org/assignments/service-names-port-numbers/service-names-port-numbers.xhtml
  - title: "MDN: How the web works"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Getting_started/Web_standards/How_the_web_works
  - title: "Wikipedia: Internet protocol suite"
    url: https://en.wikipedia.org/wiki/Internet_protocol_suite
---

## Why this matters

"The internet is down" is how users report almost anything: a dead Wi-Fi access point, an expired certificate, a DNS server that stopped answering, a full disk on a web server. Behind every click is a chain of services, and a problem in any link looks the same to the user. Knowing the chain is what lets you go straight to the broken link instead of restarting things at random.

## Opening a website, step by step

When a user on an office laptop opens `https://portal.example.ru`:

1. **Link and address**: the laptop has a working link (cable or Wi-Fi association) and an IP address, gateway and DNS servers, usually from **DHCP**.
2. **Name resolution**: the OS asks its **DNS** resolver for the name; the resolver answers from cache or asks the DNS hierarchy.
3. **Routing**: packets go to the default gateway, through routers, firewalls and maybe a proxy or NAT.
4. **TCP connection**: a three-way handshake to port 443 (or a QUIC connection over UDP 443 for HTTP/3).
5. **TLS**: certificate checked against trusted CAs and the **current time** (wrong clocks break TLS, which is why **NTP** matters).
6. **HTTP request**: often through a **load balancer** and **reverse proxy** to an application server.
7. **Back-end services**: the application talks to databases, directory services (LDAP/AD), file shares, other APIs, and sends email via **SMTP**.
8. **Response** returns along the same path.

You can watch the first part of this chain from Python; here against a small server on the same machine so it runs anywhere:

```python
import http.server, socket, threading, time

server = http.server.ThreadingHTTPServer(("127.0.0.1", 18080), http.server.SimpleHTTPRequestHandler)
server.RequestHandlerClass.log_message = lambda *a: None          # keep output quiet
threading.Thread(target=server.serve_forever, daemon=True).start()
port = server.server_address[1]

t0 = time.perf_counter()
addr = socket.getaddrinfo("localhost", port, socket.AF_INET, socket.SOCK_STREAM)[0][4]     # 1. name resolution
t1 = time.perf_counter()
s = socket.create_connection(addr, timeout=3)                                               # 2. TCP handshake
t2 = time.perf_counter()
s.sendall(b"GET / HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n")             # 3. HTTP request
first = s.recv(4096)
t3 = time.perf_counter()
s.close(); server.shutdown()

print("resolved localhost to", addr)
print("status line:", first.split(b"\r\n")[0].decode())
print("steps completed in order: DNS lookup -> TCP connect -> request -> first byte", t0 < t1 < t2 < t3)
print(f"bytes in first response chunk: {len(first)}")
```

```text
resolved localhost to ('127.0.0.1', 18080)
status line: HTTP/1.0 200 OK
steps completed in order: DNS lookup -> TCP connect -> request -> first byte True
bytes in first response chunk: 2836
```

On a real network each step takes measurable time and each can fail separately. Tools like `curl -w` (lesson 1.2) report the same breakdown with timings, which tells you immediately whether a "slow website" is slow DNS, a slow connection or a slow application.

## Services, layers and ports

| Service | Protocol / port | Layer | Depends on |
|---|---|---|---|
| DHCP | UDP 67/68 | Application (bootstraps IP) | Link, relays on routers |
| DNS | UDP/TCP 53; DoT 853, DoH 443 | Application | IP, upstream resolvers |
| NTP | UDP 123 | Application | IP, DNS (for server names) |
| HTTP/HTTPS | TCP 80/443, QUIC UDP 443 | Application | DNS, TLS, time, back ends |
| SMTP | TCP 25 (server-to-server), 587/465 (submission) | Application | DNS (MX, SPF, DKIM, DMARC records), TLS |
| SMB / NFS | TCP 445 / TCP 2049 | Application | DNS, directory authentication |
| SSH | TCP 22 | Application | Keys, DNS |
| VPN | UDP 500/4500 (IPsec), UDP 51820 (WireGuard), TCP/UDP 443 (TLS VPNs) | Network/transport tunnel | Routing, firewalls, authentication |
| LDAP / Kerberos | TCP 389/636, 88 | Application | DNS (SRV records), **time** (Kerberos fails with >5 minutes skew) |

## Dependencies

Services depend on each other, and failures cascade: DNS down means almost everything appears down; wrong time breaks Kerberos sign-in and TLS; an expired certificate on the reverse proxy breaks every app behind it; a full disk on the mail relay stops all outgoing email. Draw a **dependency map** for your services (lesson 6.2): when an alert fires, it tells you which other alerts are symptoms.

## Common mistakes

- **Restarting things at random** instead of locating the failing step.
- **Forgetting DNS and time** as root causes.
- **Assuming a problem is "the network"** when the service or client is at fault.
- **No dependency map**, so twenty alerts look like twenty problems.
- **Testing from the wrong place** (your admin workstation has different DNS, routes or proxy settings than the user).

## Try it

Users in one office say "the CRM doesn't open", but users in other offices are fine, and the CRM's own monitoring is green. Which steps of the chain do you suspect, and what would you check first?

Possible answer: something specific to that office: its DHCP (wrong DNS servers handed out), its local DNS resolver or forwarder, its link/VPN to the data centre or a firewall rule, or a proxy setting. From a user's PC in that office: check `ipconfig /all` or `ip a` (address, gateway, DNS), resolve the CRM name, test TCP to its port (`Test-NetConnection` / `nc -vz`), and try `curl -v` to see where it fails. Comparing with a PC in a working office isolates the difference.

## Summary

- Opening a website involves link, DHCP, DNS, routing, TCP or QUIC, TLS (with correct time), HTTP, proxies, load balancers and back-end services.
- Know each service's protocol, port and dependencies; DNS and time underpin almost everything.
- Map dependencies so you can tell root causes from symptoms, and test from where the user is.

## Key terms

- **Service dependency:** One service needing another to work.
- **Port:** A number identifying a service on a host.
- **Reverse proxy:** A server receiving requests on behalf of back-end servers.
- **Three-way handshake:** SYN, SYN-ACK, ACK opening a TCP connection.
- **Cascading failure:** A failure causing other services to fail.
