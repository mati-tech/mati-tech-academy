---
title: Scaling web applications
module: 2
position: 1
minutes: 30
objectives:
  - Compare vertical and horizontal scaling
  - Make services stateless by moving sessions and files out
  - Choose load-balancing algorithms and configure health checks
  - Scale automatically and across zones and regions
skills: [system-design-fundamentals]
sources:
  - title: "NGINX documentation: HTTP load balancing"
    url: https://docs.nginx.com/nginx/admin-guide/load-balancer/http-load-balancer/
  - title: "AWS: Elastic Load Balancing features"
    url: https://aws.amazon.com/elasticloadbalancing/features/
  - title: "The Twelve-Factor App"
    url: https://12factor.net/
---

## Why this matters

When your app becomes popular, one server stops being enough, and if that one server fails, everything is down. Scaling the application tier correctly gives you both capacity and availability, and it's usually the easiest tier to scale, as long as you design for it.

## Vertical vs horizontal

- **Vertical scaling (scale up):** a bigger machine (more CPU, RAM). Simple, no code changes, but has a ceiling, gets expensive, and is still a single point of failure.
- **Horizontal scaling (scale out):** more machines behind a load balancer. Nearly unlimited and gives redundancy, but needs stateless services and more operational work.

Use vertical first when it's cheap (it often is: a large server goes a long way), and horizontal for availability and growth. Databases usually scale vertically first; application servers horizontally.

## Make services stateless

A server is **stateful** if a user's next request must reach the same server. Move state out:

| State | Move it to |
| --- | --- |
| Sessions | Signed tokens (JWT) or a shared session store (Redis) |
| Uploaded files | Object storage |
| In-memory caches that must be consistent | Shared cache (Redis) |
| Scheduled jobs | A scheduler or job queue with one runner |
| Local config | Environment variables / config service |

Then any instance can serve any request, and instances can be replaced at any time. **Sticky sessions** (the load balancer pins a user to one server) are a workaround for stateful apps; they hurt balancing and failover.

## Load balancing

- **Layer 4** (TCP/UDP): fast, forwards connections without looking at content.
- **Layer 7** (HTTP): routes by host, path, headers; terminates TLS; can retry, rewrite and add headers.

Algorithms:

- **Round robin:** in turn; fine when requests are similar.
- **Least connections / least outstanding requests:** better when requests vary in cost.
- **Weighted:** bigger servers get more.
- **Consistent hashing** on a key (user ID): the same key goes to the same server, useful for caches and sharded state.

**Health checks** remove failing instances: the load balancer calls `/ready` every few seconds; after N failures it stops sending traffic. Use **connection draining** during deploys so in-flight requests finish.

The load balancer itself must not be a single point of failure: cloud load balancers are redundant; self-managed ones run in pairs (keepalived with a floating IP) or behind DNS.

## Autoscaling

Add instances when load rises, remove them when it falls: by CPU, request rate, queue length or schedule (scale up before 09:00 exams). Keep a **minimum** for availability (at least 2, in different zones), set a **maximum** to cap cost, and remember new instances take time to start: scale early, keep headroom.

## Zones and regions

- Run instances in at least **two availability zones** (separate data centres in one region): survives a data-centre failure with little added latency.
- **Multiple regions** for global users or surviving a whole-region outage: much harder, mainly because of the data (module 3). Route users with latency-based or geo DNS, or anycast.

## Common mistakes

- **Sessions or uploads on local disk**, breaking when a second server is added.
- **Health checks that always return 200**, so broken instances keep getting traffic.
- **All instances in one zone.**
- **Autoscaling the app while the database is the real bottleneck.**

## Try it

1. An app stores logged-in sessions in server memory. After adding a second server, users are randomly logged out. Why, and what are two fixes?
2. Requests to your API vary from 5 ms to 3 s. Which load-balancing algorithm suits it?

Possible answers: 1. Each server only knows its own sessions, so a request landing on the other server looks logged out. Fixes: a shared session store (Redis), or stateless signed tokens; sticky sessions only as a temporary workaround. 2. Least outstanding requests (least connections), so servers busy with slow requests get fewer new ones; round robin would overload unlucky servers.

## Summary

- Scale up for simplicity, scale out for capacity and availability.
- Make app servers stateless: sessions, files and caches move to shared services.
- Load balancers (L4/L7) with suitable algorithms, health checks and draining; avoid the LB as a single point of failure.
- Autoscale with minimums across zones and headroom; multi-region is mainly a data problem.

## Key terms

- **Vertical / horizontal scaling:** Bigger machines / more machines.
- **Stateless service:** Any instance can handle any request.
- **Sticky session:** Pinning a user to one server.
- **Health check:** A probe to decide whether an instance should receive traffic.
- **Availability zone:** An isolated data centre within a cloud region.
- **Autoscaling:** Automatically changing the number of instances.
