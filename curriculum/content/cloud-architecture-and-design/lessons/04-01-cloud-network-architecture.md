---
title: Cloud network architecture
module: 4
position: 1
minutes: 35
objectives:
  - Plan IP addressing and segment networks into tiers
  - Design hub-and-spoke networks with transit gateways or hub VNets
  - Connect on-premises networks with VPN and dedicated links
  - Reach cloud services privately and control egress
skills: [cloud-networking-security, cloud-resilience-design]
sources:
  - title: "AWS: Building a scalable and secure multi-VPC network infrastructure"
    url: https://docs.aws.amazon.com/whitepapers/latest/building-scalable-secure-multi-vpc-network-infrastructure/welcome.html
  - title: "Azure: Hub-spoke network topology"
    url: https://learn.microsoft.com/en-us/azure/architecture/networking/architecture/hub-spoke
  - title: "Google Cloud: VPC design best practices"
    url: https://cloud.google.com/architecture/best-practices-vpc-design
---

## Why this matters

Network mistakes are expensive to fix later: overlapping IP ranges that can't be connected, databases reachable from the internet, a mesh of fifty peering connections nobody understands, or a surprise bill for traffic through NAT gateways. A planned network keeps workloads isolated, connected where needed, and observable.

## IP address planning

- Give each VPC/VNet a **non-overlapping** private range from an organisation-wide plan (for example `10.0.0.0/8` split by region and environment), including on-premises ranges, so anything may be connected later.
- Size generously: Kubernetes and serverless can consume many IPs (a `/16` per production VPC is common; `/20` or more for smaller ones).
- Use an IP address manager (AWS VPC IPAM, Azure IPAM features, NetBox) to allocate ranges.

```text
10.0.0.0/8 organisation
├── 10.10.0.0/16  eu-central-1 prod-shop
├── 10.11.0.0/16  eu-central-1 nonprod-shop
├── 10.20.0.0/16  eu-west-1 prod-shop (DR)
├── 10.100.0.0/16 network hub
└── 172.16.0.0/12 reserved for on-premises offices
```

## Segmenting a VPC

Three tiers across at least two (preferably three) availability zones:

```text
VPC 10.10.0.0/16
├── public subnets   (load balancers, NAT gateways)          10.10.0.0/22, 10.10.4.0/22, 10.10.8.0/22
├── private subnets  (application containers, functions)     10.10.16.0/20 …
└── isolated subnets (databases, no internet route)          10.10.64.0/22 …
```

Security groups (stateful, attached to resources) define who may talk to whom: the load balancer to the app on 8080, the app to the database on 5432; nothing else. Network ACLs and firewalls add subnet- or perimeter-level controls.

## Connecting many VPCs: hub and spoke

**VPC peering** connects two networks but doesn't route transitively; with many VPCs it becomes a mesh. **Hub-and-spoke** scales better:

```text
           on-premises ══ VPN / Direct Connect ══╗
                                                 ║
   spoke: shop-prod ──┐                     ┌────╨──────────────┐
   spoke: pay-prod  ──┼── Transit Gateway ──┤ hub: inspection   │──► internet (egress firewall)
   spoke: shop-dev  ──┘   (route tables     │ firewall, DNS,    │
                           per environment) │ shared services   │
                                            └───────────────────┘
```

- AWS **Transit Gateway** (or Cloud WAN), Azure **hub VNet** or **Virtual WAN**, Google **Network Connectivity Center** / shared VPC.
- Route tables enforce segmentation: production spokes can't reach non-production ones.
- Central **egress** through a firewall in the hub for inspection and allow-lists; central **DNS** resolution (private zones, resolvers forwarding to on-premises DNS).

## Hybrid connectivity

| Option | Bandwidth / latency | Notes |
| --- | --- | --- |
| Site-to-site **VPN** over the internet | Up to ~1.25 Gbit/s per tunnel (AWS), variable latency | Quick, cheap, encrypted; use two tunnels for redundancy |
| **Dedicated link** (AWS Direct Connect, Azure ExpressRoute, Google Cloud Interconnect) | 1–100 Gbit/s, consistent latency | Weeks to provision, needs a partner or colocation; encrypt in addition (MACsec/IPsec) for sensitive data |
| SD-WAN integration | Varies | For many branch offices |

Design for redundancy (two connections, ideally different locations or a VPN backup for a dedicated link).

## Private access to services

Calls from private subnets to S3, a managed database, a registry or a SaaS API shouldn't need the internet:

- **Gateway/interface endpoints** (AWS PrivateLink), **Private Endpoints** (Azure Private Link), **Private Service Connect** (Google): the service gets a private IP inside your VPC.
- Disable **public endpoints** on databases and storage where possible.
- This also saves NAT gateway data processing charges, often a surprisingly large cost.

## Edge and inbound

Internet traffic enters through a **CDN/WAF** and **load balancers** in public subnets; nothing else is public. Use DDoS protection (AWS Shield, Azure DDoS Protection, Cloud Armor) for critical services.

## Common mistakes

- **Overlapping CIDRs** between VPCs or with on-premises networks.
- **Peering meshes** that can't be audited.
- **Databases in public subnets** or with public endpoints.
- **All traffic through NAT gateways** to reach cloud services, inflating cost.

## Try it

1. A company has 12 VPCs peered with each other and two offices with VPNs to some of them. What would you propose?
2. Your bill shows thousands of dollars for NAT gateway data processing, mostly traffic from containers to S3 and the container registry. What change helps?

Possible answers: 1. A hub-and-spoke design with a Transit Gateway (or hub VNet): attach all VPCs as spokes with route tables separating prod and non-prod, terminate office VPNs (or a dedicated link) at the hub, centralise egress inspection and DNS, fix any overlapping ranges using an IPAM plan, and remove the peering mesh. 2. Add VPC endpoints: a gateway endpoint for S3 (free) and interface endpoints for the registry (ECR API and Docker endpoints) so traffic stays private and avoids NAT processing charges.

## Summary

- Plan non-overlapping IP ranges organisation-wide and size VPCs generously.
- Segment VPCs into public, private and isolated subnets across zones, with tight security groups.
- Scale with hub-and-spoke (Transit Gateway, hub VNet, Network Connectivity Center), central egress and DNS.
- Connect on-premises with redundant VPNs or dedicated links; use private endpoints for cloud services.

## Key terms

- **CIDR block:** An IP address range, such as 10.10.0.0/16.
- **Hub-and-spoke:** A topology where spokes connect through a central hub.
- **Transit Gateway:** An AWS service routing between many VPCs and on-premises networks.
- **Private endpoint / PrivateLink:** Private connectivity to a service from inside a VPC.
- **Egress:** Outbound traffic from your network.
- **Direct Connect / ExpressRoute / Interconnect:** Dedicated private links to the cloud.
