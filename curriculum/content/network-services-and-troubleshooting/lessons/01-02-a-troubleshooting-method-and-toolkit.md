---
title: A troubleshooting method and toolkit
module: 1
position: 2
minutes: 35
objectives:
  - Apply a layered troubleshooting method
  - Use ping, traceroute, ss, ip and curl
  - Isolate whether a problem is network, service or client
skills: [network-troubleshooting]
sources:
  - title: "curl man page (--write-out variables)"
    url: https://curl.se/docs/manpage.html
  - title: "man7.org: ss(8)"
    url: https://man7.org/linux/man-pages/man8/ss.8.html
  - title: "man7.org: ip(8)"
    url: https://man7.org/linux/man-pages/man8/ip.8.html
---

## Why this matters

Good troubleshooters aren't the ones who know the most commands; they're the ones who narrow the problem down quickly and prove where it is. A repeatable method stops you from guessing, and a small toolkit used well answers most questions in minutes: does the name resolve, is the host reachable, is the port open, does the service answer correctly, and is it the same from where the user is?

## The method

1. **Define the problem precisely**: who is affected, what exactly fails (error message, URL, time), since when, what changed.
2. **Scope it**: one user, one site, one service, or everyone? Comparing working and failing cases is the fastest way to isolate.
3. **Work through the layers**, either bottom-up (link → IP → routing → DNS → port → application) or by "divide and conquer" (start in the middle: can I reach the port?).
4. **Form a hypothesis and test it** with a command whose result would prove it right or wrong.
5. **Fix**, then **verify** with the original user's test, not just yours.
6. **Document** symptom, cause, fix and prevention.

## The toolkit

| Question | Linux | Windows |
|---|---|---|
| Do I have an address, gateway, DNS? | `ip addr`, `ip route`, `resolvectl status` | `ipconfig /all` |
| Is the link up and clean? | `ip -s link`, `ethtool eth0` | `Get-NetAdapter`, `Get-NetAdapterStatistics` |
| Can I reach the host? | `ping -c 4 host` | `ping host`, `Test-NetConnection host` |
| Which path do packets take, where do they stop? | `traceroute -n host`, `mtr -n host`, `tracepath host` | `tracert -d host`, `pathping host` |
| Does the name resolve correctly? | `dig name`, `dig @server name` | `Resolve-DnsName name`, `nslookup name server` |
| Is the port open? | `nc -vz host port`, `curl -v telnet://host:port` | `Test-NetConnection host -Port 443` |
| What is listening on this server? | `ss -tlnp` | `Get-NetTCPConnection -State Listen`, `netstat -ano` |
| Does the service answer correctly? | `curl -v https://host/path`, `openssl s_client -connect host:443` | `curl.exe -v`, `Invoke-WebRequest` |
| Is a firewall in the way? | `nft list ruleset`, `iptables -L -n -v` | `Get-NetFirewallRule` |
| What's actually on the wire? | `tcpdump` (lesson 1.3) | Wireshark, `pktmon` |

Remember that `ping` uses ICMP, which is often blocked: a failed ping doesn't prove the host is down, and a successful ping doesn't prove the service works. Always test the actual port and protocol.

## Different failures look different

The error tells you which layer failed. A script testing three cases against a small local web server:

```bash
# file: layers.sh
python3 -m http.server 18081 --bind 127.0.0.1 >/dev/null 2>&1 &
SERVER=$!; sleep 1

check() {
  echo "== $1"
  curl -sS -o /dev/null -m 3 -w "HTTP %{http_code}, connect %{time_connect}s, first byte %{time_starttransfer}s\n" "$1"
  echo "curl exit code: $?"
}
check http://no-such-host.invalid/          # name doesn't resolve
check http://127.0.0.1:18099/               # host reachable, nothing listening on the port
check http://localhost:18081/               # works
check http://localhost:18081/missing.html   # service answers, but with an application error

nc -vz -w 2 127.0.0.1 18081; nc -vz -w 2 127.0.0.1 18099
kill $SERVER
```

```text
== http://no-such-host.invalid/
curl: (6) Could not resolve host: no-such-host.invalid
HTTP 000, connect Xs, first byte Xs
curl exit code: 6
== http://127.0.0.1:18099/
curl: (7) Failed to connect to 127.0.0.1 port 18099 after 0 ms: Couldn't connect to server
HTTP 000, connect Xs, first byte Xs
curl exit code: 7
== http://localhost:18081/
HTTP 200, connect Xs, first byte Xs
curl exit code: 0
== http://localhost:18081/missing.html
HTTP 404, connect Xs, first byte Xs
curl exit code: 0
Connection to 127.0.0.1 18081 port [tcp/*] succeeded!
nc: connect to 127.0.0.1 port 18099 (tcp) failed: Connection refused
```

Timings were replaced by `X` above because they vary between runs. Reading the results:

- **"Could not resolve host"** (curl exit 6): DNS problem; check the resolver and record (lesson 2.2).
- **"Couldn't connect to server"** (curl exit 7; `nc` shows the underlying "Connection refused"): the host answered but nothing listens on that port, or a firewall actively rejects; check the service and `ss -tlnp` on the server.
- **Timeout** (exit 28, not shown here): packets are silently dropped, typically by a firewall or a routing problem; use traceroute and packet capture.
- **HTTP 4xx/5xx**: the network is fine; the problem is in the web server or application (lesson 3.1).
- Other telling errors: **"certificate has expired"** or **"unable to get local issuer certificate"** (TLS), **"No route to host"** (routing or ARP), **"Network is unreachable"** (no route at all, often no default gateway).

## Timing breakdowns

For "it's slow", `curl -w` with `time_namelookup`, `time_connect`, `time_appconnect` (TLS done), `time_starttransfer` (first byte) and `time_total` splits the delay into DNS, network round trip, TLS and server processing. A first byte that arrives seconds after the connection means the server or application is slow, not the network.

## Common mistakes

- **Trusting ping** as proof either way.
- **Testing from your own machine** instead of from the user's network or the server's.
- **Changing several things at once**, so you don't know what fixed it.
- **Stopping at the workaround** ("I restarted it") without finding the cause.
- **Ignoring the exact error message**, which often names the layer.

## Try it

A user can't reach `https://intranet.example.local`. From their PC, `Resolve-DnsName` returns 10.20.0.15, `Test-NetConnection 10.20.0.15 -Port 443` fails after a long wait, and ping to 10.20.0.15 works. What do you conclude and what next?

Possible answer: DNS works and the host is reachable at the IP level, but TCP 443 times out (not refused), so something is silently dropping traffic to that port: a firewall between the user's network and the server, or the server's own host firewall, or the web service bound only to another interface (that would usually be refused rather than timeout, unless a firewall drops). Next: test 443 from another network segment and from the server itself (`ss -tlnp | grep 443`, `curl -vk https://localhost`), check firewall rules and logs for drops, and capture packets on the server to see whether SYNs arrive.

## Summary

- Define and scope the problem, work through the layers, test hypotheses, fix, verify with the user's test and document.
- Use a small toolkit (ip/ipconfig, ping, traceroute/mtr, dig, nc/Test-NetConnection, ss, curl, openssl) and always test the real port and protocol.
- Error types point to layers: cannot resolve (DNS), refused (port/service), timeout (filtering or routing), HTTP errors (application); timing breakdowns locate slowness.

## Key terms

- **Divide and conquer:** Testing in the middle of the stack to halve the search space.
- **Connection refused:** The host rejected the connection, usually nothing listening.
- **Timeout:** No answer, often silent dropping by a firewall.
- **Time to first byte:** Delay before the server's response starts.
- **mtr:** A tool combining ping and traceroute over time.
