---
title: "DNS, load balancers and CDNs"
module: 4
position: 2
minutes: 25
objectives:
  - Point a domain to a cloud application with DNS records
  - Serve HTTPS with managed certificates on a load balancer or CDN
  - Explain how a CDN speeds up and protects a site
  - Set caching rules for static and dynamic content
skills: [cloud-networking-security]
sources:
  - title: "Amazon Route 53 Developer Guide"
    url: https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/Welcome.html
  - title: "Amazon CloudFront Developer Guide"
    url: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Introduction.html
  - title: "AWS Certificate Manager User Guide"
    url: https://docs.aws.amazon.com/acm/latest/userguide/acm-overview.html
---

## Why this matters

Users type `shop.example.com`, not a load balancer's long generated name. Getting from that name to your app, over HTTPS, quickly from anywhere in the world, involves DNS, certificates and often a CDN. These are small pieces of configuration with a big effect on reliability, speed and security.

## DNS records for cloud apps

You manage records in a DNS service (your registrar, Amazon Route 53, Azure DNS, Cloudflare and others):

| Record | Points | Example |
| --- | --- | --- |
| **A / AAAA** | Name → IPv4 / IPv6 address | `vpn.example.com → 203.0.113.10` |
| **CNAME** | Name → another name | `www.example.com → my-alb-123.eu-central-1.elb.amazonaws.com` |
| **Alias / ALIAS / ANAME** (provider feature) | Like a CNAME, but allowed at the domain apex (`example.com`) | `example.com → CloudFront distribution` |
| **TXT** | Text, used for verification and email security (SPF, DMARC) | `"v=spf1 include:_spf.example.net -all"` |
| **MX** | Mail servers | `example.com → mail provider` |

Point names at **load balancers or CDNs by name**, not at their IPs, which change. **TTL** (time to live) sets how long resolvers cache a record: lower it (say to 60 seconds) before a planned change, raise it again afterwards.

DNS services can also do **health-checked failover** and **latency-based routing** between regions.

## Managed certificates

Public certificate services such as AWS Certificate Manager, or certificates built into PaaS platforms, issue and **renew certificates automatically** for load balancers and CDNs, usually after you prove control of the domain with a DNS record. That removes the most common cause of HTTPS outages: an expired certificate. Redirect HTTP to HTTPS and enable HSTS (Network Security course).

## CDNs

A **content delivery network** (Amazon CloudFront, Azure Front Door, Google Cloud CDN, Cloudflare and others) caches content at **edge locations** close to users:

- **Faster:** a user in Almaty fetches images from a nearby edge, not from your origin in Frankfurt.
- **Cheaper and lighter:** the origin serves each file once per cache period instead of for every user.
- **Safer:** the CDN absorbs traffic spikes and many DDoS attacks; you can add a web application firewall; the origin (a private bucket or a load balancer) can accept traffic only from the CDN.

## Caching rules

Caching is controlled mainly by HTTP headers your app or bucket sends:

- Static, versioned files (`app.3f2a9c.js`, images): `Cache-Control: public, max-age=31536000, immutable`, cached for a year; a new version gets a new file name.
- HTML pages that change: short caching (`max-age=60`) or `no-cache` (revalidate every time).
- Personal or private pages (account, cart): `Cache-Control: private, no-store`, never cached at the CDN.

After deploying changed files without new names, you can **invalidate** cached paths, but versioned file names are cleaner and free.

## Common mistakes

- **Pointing DNS at an IP address** of a load balancer that can change.
- **Caching personal pages** at the CDN, showing one user's data to another.
- **Long TTLs before a migration**, so users keep going to the old address.
- **Leaving the origin open to everyone**, so attackers bypass the CDN and its protections.

## Try it

Design the setup for `shop.example.com` with static assets and an API behind a load balancer.

Possible answer: a CDN distribution with a managed certificate for `shop.example.com`, an alias record at the apex (and a CNAME for `www`); two origins: a private bucket for `/static/*` (versioned files, cached for a year) and the load balancer for `/api/*` (no caching or short caching, forwarding the needed headers and cookies); HTTP redirected to HTTPS; the load balancer accepting traffic only from the CDN (provider-managed prefix lists or a secret header) and a WAF on the CDN.

## Summary

- DNS maps names to your load balancer or CDN; use CNAME or alias records and sensible TTLs.
- Managed certificates renew automatically on load balancers and CDNs.
- CDNs cache at the edge for speed, lower cost and protection.
- Control caching with headers: long for versioned static files, short or none for dynamic and private content.

## Key terms

- **CNAME:** A DNS record pointing one name to another.
- **Alias record:** A provider feature that behaves like a CNAME at the domain apex.
- **TTL:** How long DNS answers are cached.
- **CDN:** A network of edge servers caching content close to users.
- **Origin:** The server or bucket a CDN fetches content from.
- **Cache-Control:** The HTTP header that controls caching.
