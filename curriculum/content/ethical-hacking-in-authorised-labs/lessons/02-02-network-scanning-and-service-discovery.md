---
title: Network scanning and service discovery
module: 2
position: 2
minutes: 40
objectives:
  - Find live hosts and open ports
  - Identify services and versions
  - Scan without causing harm
skills: [pentest-discovery-exploitation]
sources:
  - title: "Nmap reference guide"
    url: https://nmap.org/book/man.html
  - title: "Nmap: Port scanning techniques"
    url: https://nmap.org/book/man-port-scanning-techniques.html
  - title: "RFC 9293: Transmission Control Protocol"
    url: https://www.rfc-editor.org/rfc/rfc9293
---

## Why this matters

Scanning turns a list of addresses into a map: which hosts are alive, which ports are open, and what software answers on them. It's the first **active** step of most tests, and the basis of good defence too, since you can't secure services you don't know about. Done carelessly, scanning can overload fragile devices or trigger alarms; done well, it's fast, accurate and safe.

## How port scanning works

- **TCP connect scan** (`nmap -sT`): complete the three-way handshake. An open port answers SYN-ACK; a closed port answers RST; a filtered port (firewall) answers nothing or an ICMP error.
- **SYN scan** (`nmap -sS`, needs root): send SYN, read the reply, never complete the connection. Faster and the default as root.
- **UDP scan** (`-sU`): slow and ambiguous, because open UDP services often don't reply.
- **Host discovery** (`-sn`): ARP on local networks, ICMP and TCP probes elsewhere.
- **Service and version detection** (`-sV`): send probes and match banners against a database; `-O` guesses the OS; NSE scripts (`-sC`) run safe checks.

A typical sequence: `nmap -sn 10.66.0.0/24` (who's alive), `nmap -p- --min-rate 1000 10.66.0.20` (all TCP ports), then `nmap -sV -sC -p 21,22,80,445 10.66.0.20` on the open ones.

## A connect scanner on your own machine

The example starts three small services on this machine (a fake FTP, an HTTP server and an SSH-like banner), then scans `127.0.0.1` with a minimal connect scanner and grabs banners, the same logic `nmap -sT -sV` uses:

```python
import socket, threading, http.server, time, concurrent.futures as cf
def banner_server(port, banner):
    s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind(("127.0.0.1", port)); s.listen()
    def loop():
        while True:
            c, _ = s.accept(); c.sendall(banner); c.close()
    threading.Thread(target=loop, daemon=True).start()
banner_server(2121, b"220 (vsFTPd 2.3.4)\r\n")
banner_server(2222, b"SSH-2.0-OpenSSH_7.2p2 Ubuntu-4ubuntu2.8\r\n")
class H(http.server.BaseHTTPRequestHandler):
    server_version = "Apache/2.4.29"; sys_version = ""
    def do_HEAD(self): self.send_response(200); self.end_headers()
    def log_message(self, *a): pass
threading.Thread(target=http.server.HTTPServer(("127.0.0.1", 8080), H).serve_forever, daemon=True).start()
time.sleep(0.3)

def probe(port, host="127.0.0.1"):
    s = socket.socket(); s.settimeout(0.5)
    try:
        s.connect((host, port))
    except (ConnectionRefusedError, socket.timeout, OSError):
        return port, "closed", ""
    try:
        data = s.recv(200)
        if not data:
            raise socket.timeout
    except socket.timeout:                                       # silent service: try HTTP
        s.sendall(b"HEAD / HTTP/1.0\r\n\r\n"); data = s.recv(400)
    s.close()
    first = data.decode(errors="replace").splitlines()
    server = next((l for l in first if l.lower().startswith("server:")), first[0] if first else "")
    return port, "open", server.strip()

ports = [21, 22, 80, 443, 2121, 2222, 3306, 8080, 8443]
t0 = time.perf_counter()
with cf.ThreadPoolExecutor(16) as pool:                          # limited parallelism: gentle on targets
    results = list(pool.map(probe, ports))
for port, state, banner in results:
    if state == "open": print(f"{port:>5}/tcp open    {banner}")
print(f"{sum(r[1] == 'closed' for r in results)} closed ports not shown; scan took {time.perf_counter() - t0:.2f} s")
```

```text
 2121/tcp open    220 (vsFTPd 2.3.4)
 2222/tcp open    SSH-2.0-OpenSSH_7.2p2 Ubuntu-4ubuntu2.8
 8080/tcp open    Server: Apache/2.4.29
6 closed ports not shown; scan took 0.51 s
```

Three open ports, each announcing software and a version: vsFTPd 2.3.4, OpenSSH 7.2p2 on Ubuntu, Apache 2.4.29. Banners can lie (administrators sometimes change them), so versions are leads to verify, not facts. On real networks, `nmap` does this far more completely, including UDP, OS detection and thousands of service fingerprints.

## Scanning safely

- Start with **lower rates** on unknown networks (`-T3` or explicit `--max-rate`); fragile devices (printers, PLCs, medical devices) can crash under aggressive scans.
- Scan **only** in-scope addresses (`-iL scope.txt`, `--exclude-file`).
- Save everything (`-oA name`) with timestamps for the report and for the client to correlate with their logs.
- Coordinate with the client's SOC if detection isn't being tested.

## Common mistakes

- **Scanning only the top 1,000 ports** and missing services on high ports.
- **Ignoring UDP** (DNS, SNMP, TFTP often hide there).
- **Trusting banners** as exact versions.
- **Aggressive timing** on fragile networks.
- **Not saving raw output.**

## Try it

You scan an industrial site's office network and find a host with ports 102 (S7comm) and 502 (Modbus) open. What do you do?

Possible answer: stop active probing of that host. Those ports indicate industrial control equipment (Siemens S7, Modbus devices), which can malfunction under scans and may control physical processes. Check whether it's in scope (it may be an excluded OT network bridged into the office LAN by mistake); report it promptly as a finding ("OT device reachable from the office network"); only continue with explicit approval and OT-safe methods, ideally passive monitoring.

## Summary

- Scans find live hosts, open ports and services; connect and SYN scans read TCP handshake responses, UDP needs special care.
- Version detection and banners give leads to verify against vulnerability data.
- Scan only in-scope targets, at safe rates, saving all output and coordinating with the client.

## Key terms

- **Port scan:** Probing ports to find open services.
- **TCP connect / SYN scan:** Full-handshake scan / half-open scan.
- **Banner grabbing:** Reading the identification a service sends.
- **Filtered port:** A port whose probes are blocked by a firewall.
- **NSE:** The Nmap Scripting Engine for extra checks.
