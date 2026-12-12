---
title: Network security in the cloud
module: 3
position: 2
minutes: 30
objectives:
  - Segment cloud networks with security groups, NACLs and cloud firewalls
  - Keep services private with private endpoints and controlled egress
  - Defend the edge with WAF, DDoS protection and secure remote access
  - Use flow logs for visibility
skills: [cloud-security-posture]
sources:
  - title: "AWS: Security best practices for your VPC"
    url: https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-best-practices.html
  - title: "Azure: Network security best practices"
    url: https://learn.microsoft.com/en-us/azure/security/fundamentals/network-best-practices
  - title: "OWASP Core Rule Set"
    url: https://coreruleset.org/
---

## Why this matters

Identity is the main perimeter, but network controls still matter: they limit what an attacker can reach after compromising one workload, keep databases off the internet, stop data leaving to unknown destinations, and absorb attacks at the edge. In the cloud these controls are software, configured per resource, so they can be precise, and also precisely wrong.

## Layers of network control

| Control | Scope | Notes |
| --- | --- | --- |
| **Security groups / NSGs / VPC firewall rules** | Per resource (network interface) | Stateful allow rules; reference other groups instead of IPs ("app SG may reach db SG on 5432") |
| **Network ACLs** | Per subnet | Stateless; coarse extra layer |
| **Cloud firewalls** (AWS Network Firewall, Azure Firewall, Cloud NGFW) | Central, in the hub | Domain/FQDN filtering, IDS/IPS, egress allow-lists |
| **WAF** | HTTP at the edge or load balancer | OWASP rules, rate limits, bot control |
| **DDoS protection** | Edge and public IPs | Basic always on; advanced tiers for critical services |
| **Private endpoints** | Service access | Keep traffic to managed services off the internet |

## Segmentation rules of thumb

- **Default deny**: start with no inbound access; add specific rules.
- **Tiers**: public load balancers only in public subnets; apps in private subnets; databases in isolated subnets reachable only from the app tier.
- **Reference security groups**, not wide CIDR ranges, so rules follow workloads as they scale.
- **No `0.0.0.0/0` on administrative ports** (22, 3389, database ports). Use Session Manager / Bastion / IAP (identity-aware proxy) for admin access without open ports.
- Separate production from non-production at the network level (and the account level).
- In Kubernetes, add **NetworkPolicies** (see the Kubernetes course).

## Egress control

Most guides focus on inbound traffic, but **outbound** control stops data exfiltration, command-and-control and SSRF reaching internal metadata:

- Route egress through a central firewall or proxy with **allow-listed domains** (package registries, payment provider APIs).
- Use **private endpoints** for cloud services so they don't need internet egress at all.
- Block access to metadata endpoints from containers that don't need them.
- DNS firewalls (Route 53 Resolver DNS Firewall, Azure DNS security policy) block known-malicious domains.

## The edge

- **WAF** with managed rule sets (OWASP Top 10 protections such as SQL injection and XSS patterns), rate-based rules for login and API endpoints, geo rules where justified, and bot control. Start in count/log mode, tune, then block.
- **DDoS:** network-layer protection is included; advanced tiers (AWS Shield Advanced, Azure DDoS Network Protection, Cloud Armor Enterprise) add response teams and cost protection for critical services. Absorb with CDNs and autoscaling.
- **TLS** termination with modern ciphers at the edge.

## Zero trust access

Instead of VPNs that put users "inside" the network, identity-aware access gives each user access to specific applications after checking identity, device and context (Google IAP, Microsoft Entra Private Access/App Proxy, AWS Verified Access, Cloudflare Access). Every request is authenticated and authorised; the network location grants nothing by itself.

## Visibility: flow logs

Enable **VPC/NSG/VPC flow logs** (at least for production and sensitive subnets) to see accepted and rejected connections: useful for investigations, finding unexpected traffic and tightening rules. Analyse with Athena, Log Analytics or a SIEM; managed detection (GuardDuty, Defender) uses them too.

## Common mistakes

- **SSH or RDP open to the internet.**
- **Security groups with broad CIDR rules** that grew over time.
- **No egress control**, so a compromised workload can send data anywhere.
- **WAF in block mode without tuning**, breaking legitimate users (or in count mode forever).

## Try it

1. Write security group rules (in words) for a three-tier app: load balancer, app containers on port 8080, PostgreSQL.
2. A container was compromised and is sending data to an unknown server. Which network controls would have prevented or detected it?

Possible answers: 1. LB SG: inbound 443 from 0.0.0.0/0 (or the CDN's ranges), outbound 8080 to the app SG; app SG: inbound 8080 from the LB SG only, outbound 5432 to the DB SG plus allowed egress via the proxy/endpoints; DB SG: inbound 5432 from the app SG only, no outbound needed beyond responses. 2. Egress through a firewall/proxy with domain allow-lists (blocks unknown destinations), DNS firewall, private endpoints instead of internet egress, and detection via flow logs and threat detection (GuardDuty/Defender findings for unusual outbound traffic or known-bad IPs).

## Summary

- Combine security groups (stateful, reference-based), NACLs, central firewalls, WAF, DDoS protection and private endpoints.
- Default deny, tiered subnets, no open admin ports; admin access through identity-aware tools.
- Control egress with allow-lists, private endpoints and DNS filtering.
- Protect the edge with tuned WAF rules and DDoS protection; use zero trust access; enable flow logs.

## Key terms

- **Security group / NSG:** Stateful, resource-level firewall rules.
- **Network ACL:** Stateless, subnet-level rules.
- **WAF:** Web application firewall filtering HTTP requests.
- **Egress filtering:** Controlling outbound connections.
- **Identity-aware proxy:** Access to applications based on identity and context rather than network location.
- **Flow logs:** Records of network connections.
