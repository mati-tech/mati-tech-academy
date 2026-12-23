---
title: Load balancing and high availability
module: 4
position: 3
minutes: 35
objectives:
  - Explain load balancing methods and health checks
  - Design for failover
  - Troubleshoot balanced services
skills: [network-service-operations]
sources:
  - title: "HAProxy documentation"
    url: https://docs.haproxy.org/
  - title: "keepalived documentation (VRRP)"
    url: https://keepalived.readthedocs.io/
  - title: "Google SRE book: Load balancing in the datacenter"
    url: https://sre.google/sre-book/load-balancing-datacenter/
---

## Why this matters

A single server is a single point of failure, and it limits how many users you can serve. **Load balancers** spread requests over several servers and stop sending traffic to unhealthy ones; **high availability** designs make sure that the load balancer, the firewall or the database isn't itself the single point of failure. Done well, users never notice a server dying; done badly, a "highly available" setup fails in more complicated ways than a single server.

## Layer 4 and layer 7

- **Layer 4** (TCP/UDP) balancers forward connections by address and port: fast, protocol-agnostic (HAProxy in TCP mode, LVS/IPVS, cloud network load balancers, many firewalls).
- **Layer 7** (HTTP) balancers understand requests: route by host or path, terminate TLS, add headers, retry idempotent requests, do **sticky sessions** with cookies (nginx, HAProxy HTTP mode, Envoy, cloud application load balancers).

## Algorithms

- **Round robin**: each server in turn; fine when requests are similar.
- **Weighted**: bigger servers get more.
- **Least connections / least outstanding requests**: send to the least busy; better when request times vary.
- **Hashing** (source IP, URL, consistent hashing): same client or key goes to the same server, useful for caches.

A simulation with one slow server shows why the choice matters:

```python
import heapq, random

def simulate(policy, n_requests=6000, servers=("app1", "app2", "app3"), seed=4):
    rnd = random.Random(seed)
    speed = {"app1": 1.0, "app2": 1.0, "app3": 3.0}            # app3 is three times slower (noisy neighbour, bad disk)
    busy = {s: [] for s in servers}                              # finish times of requests in progress
    latencies, rr, t = [], 0, 0.0
    for _ in range(n_requests):
        t += rnd.expovariate(25)                                 # 25 requests per second arriving
        for s in servers:
            while busy[s] and busy[s][0] <= t: heapq.heappop(busy[s])
        if policy == "round robin":
            s = servers[rr % len(servers)]; rr += 1
        else:
            s = min(servers, key=lambda x: len(busy[x]))
        service = rnd.expovariate(1 / 0.08) * speed[s]           # mean 80 ms on a healthy server
        # a server handles 4 requests in parallel; beyond that requests queue
        start = t if len(busy[s]) < 4 else sorted(busy[s])[len(busy[s]) - 4]
        finish = start + service
        heapq.heappush(busy[s], finish)
        latencies.append(finish - t)
    latencies.sort()
    pct = lambda p: latencies[int(p * len(latencies)) - 1] * 1000
    return pct(0.5), pct(0.95), pct(0.99)

for policy in ["round robin", "least connections"]:
    p50, p95, p99 = simulate(policy)
    print(f"{policy:18} p50 {p50:6.0f} ms   p95 {p95:6.0f} ms   p99 {p99:6.0f} ms")
```

```text
round robin        p50     76 ms   p95    482 ms   p99    803 ms
least connections  p50     62 ms   p95    331 ms   p99    669 ms
```

Round robin keeps sending a third of the traffic to the slow server, so the slowest requests (the p95 and p99 that users complain about) get noticeably worse (here p95 482 ms against 331 ms); least connections sends fewer requests to the busy server. Look at **percentiles**, not averages, when judging balanced services.

## Health checks

- **Passive**: mark a server down after failed requests (nginx `max_fails`).
- **Active**: probe each server regularly (`GET /healthz` expecting 200 within 2 s), with thresholds like "down after 3 failures, up after 2 successes" to avoid flapping.
- Make health endpoints meaningful but cheap: check the app's essential dependencies (database connection) without heavy queries; separate **liveness** (process alive) from **readiness** (ready for traffic).
- **Connection draining**: during deployments, stop sending new requests to a server and let existing ones finish.

## High availability for the infrastructure

- **Active/passive pairs** with a floating **virtual IP** using **VRRP** (keepalived, firewall clusters): the standby takes over the IP if the active fails.
- **Active/active** with DNS or anycast, or cloud load balancers that are redundant by design.
- **Avoid split brain**: both nodes thinking they're active (use a dedicated heartbeat link, a quorum/witness, fencing).
- Redundant **power, network paths and zones/data centres**; remove hidden single points (one DNS server, one switch, one certificate on one box).
- **Test failover regularly**; untested failover often fails when needed.

## Troubleshooting balanced services

- **Intermittent errors** ("every third request fails"): one bad back end; check per-backend stats (HAProxy stats page, upstream logs with `$upstream_addr`).
- **Users logged out randomly**: sessions stored locally on each server without sticky sessions or shared session storage.
- **Client IPs all look like the balancer's**: pass and trust `X-Forwarded-For` or the PROXY protocol.
- **Health checks green but users see errors**: the check tests too little (process alive but database unreachable).
- **Failover didn't happen**: VRRP blocked by the network (multicast), priorities misconfigured, health tracking not configured.

## Common mistakes

- **Shallow health checks** that only test the port.
- **Single load balancer** in front of redundant servers.
- **Sticky sessions hiding** a design that can't survive a server loss.
- **Averages instead of percentiles** in monitoring.
- **Never testing failover.**

## Try it

Users report that about one in four requests to the portal returns an error since yesterday's deployment. There are four back ends behind HAProxy and health checks are all green. What do you do?

Possible answer: check per-backend error rates in HAProxy stats or logs (`$upstream_addr` / server name with status codes) to find the one returning errors; the health check probably only tests something the broken version still passes (for example TCP connect or a static `/healthz`). Take that server out of rotation (drain), compare its version and configuration with the others, fix or roll back, and improve the health check to cover the failing functionality (readiness including key dependencies).

## Summary

- Layer 4 balancers forward connections; layer 7 balancers route HTTP requests, terminate TLS and handle sessions.
- Choose algorithms to fit (least connections handles uneven servers better than round robin); judge by percentiles.
- Use meaningful active health checks, draining, redundant balancers with VRRP or cloud HA, avoid split brain and test failover; troubleshoot with per-backend statistics.

## Key terms

- **Load balancer:** Distributes traffic across servers.
- **Health check:** A probe deciding whether a server receives traffic.
- **Sticky session:** Keeping a client on the same back end.
- **VRRP:** Protocol for a floating virtual IP between devices.
- **Split brain:** Both nodes of a pair acting as primary.
- **Percentile (p95/p99):** The value below which 95% or 99% of measurements fall.
