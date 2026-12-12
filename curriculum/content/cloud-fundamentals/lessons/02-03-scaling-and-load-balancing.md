---
title: Scaling and load balancing
module: 2
position: 3
minutes: 25
objectives:
  - Compare vertical and horizontal scaling
  - Explain how a load balancer and health checks work
  - Configure auto scaling with sensible limits
  - Design stateless application servers
skills: [cloud-compute-storage]
sources:
  - title: "Elastic Load Balancing User Guide"
    url: https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/what-is-load-balancing.html
  - title: "Amazon EC2 Auto Scaling User Guide"
    url: https://docs.aws.amazon.com/autoscaling/ec2/userguide/what-is-amazon-ec2-auto-scaling.html
---

## Why this matters

A single server is a single point of failure, and it has a ceiling. When traffic doubles on a sale day, or one data centre has a problem, a well-designed cloud application adds capacity automatically and routes around failures. That's elasticity, one of the main reasons to use the cloud.

## Vertical and horizontal scaling

- **Vertical scaling (scale up):** a bigger machine. Simple, but limited, usually needs a restart, and is still one machine.
- **Horizontal scaling (scale out):** more machines of the same size behind a load balancer. Practically unlimited, and survives the loss of one machine. This is the cloud way, but the app must be designed for it.

## Load balancers

A **load balancer** receives requests at one address and spreads them across a pool of servers (targets):

- It runs **health checks**, for example requesting `/health` every 30 seconds, and stops sending traffic to targets that fail.
- It spans **several availability zones**, so one zone failing doesn't take the app down.
- **Layer 7** (HTTP) load balancers (AWS Application Load Balancer) can route by path or host name and handle TLS certificates; **layer 4** (TCP/UDP) ones (Network Load Balancer) are for other protocols and very high throughput.

Users connect to the load balancer's DNS name (often through your own domain, lesson 4.2); the servers themselves can stay in private subnets.

## Auto scaling

An **auto scaling group** keeps a number of identical instances (from a template with the image and user data) between limits:

- **Minimum** (for example 2, one per AZ, for availability).
- **Maximum** (for example 10, to cap cost and protect the database).
- **Desired**, adjusted by a policy such as **target tracking**: "keep average CPU around 50%".

If an instance fails its health check, the group replaces it. Managed container services and functions scale in similar ways; you mostly set the limits.

Scaling takes time (minutes for VMs to boot), so keep headroom, and use scheduled scaling for predictable peaks.

## Stateless servers

Horizontal scaling works only if any server can handle any request:

- Store **sessions** in a database or cache (such as Redis), not in a server's memory.
- Store **uploaded files** in object storage (lesson 3.1), not on a server's disk.
- Keep **configuration** in environment variables or a parameter store, identical for every server.
- Make servers **replaceable**: created from a template, never fixed by hand.

## Common mistakes

- **Only one instance or one AZ** for a production app.
- **No maximum**, so a bug or attack scales you into a huge bill.
- **Health checks that always pass** (checking only that the web server answers, not that the app works) or that are too strict and kill healthy servers during slow starts.
- **Local sessions or files**, so users get logged out or lose uploads when they hit another server.

## Try it

An online shop normally needs 2 servers and up to 8 during sales. Each server handles about 200 requests per second. Design the scaling setup.

Possible answer: an HTTP load balancer across two (or three) AZs with a `/health` check; an auto scaling group with minimum 2 (one per AZ), maximum 8 (or 10 for headroom), target tracking at about 50–60% CPU or on requests per target (around 150 per second, below the 200 limit); scheduled scale-out before announced sales; sessions in a shared cache and images in object storage.

## Summary

- Scale up for simplicity, scale out for capacity and resilience.
- Load balancers spread traffic across AZs and use health checks to avoid broken servers.
- Auto scaling groups keep instance counts between a minimum and a maximum, driven by policies.
- Horizontal scaling needs stateless, replaceable servers.

## Key terms

- **Vertical / horizontal scaling:** Bigger machines / more machines.
- **Load balancer:** A service that spreads requests across targets.
- **Health check:** A regular test of whether a target can serve traffic.
- **Auto scaling group:** A managed group of instances that grows and shrinks automatically.
- **Stateless:** Not storing user-specific data locally between requests.
