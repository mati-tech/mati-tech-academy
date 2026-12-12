---
title: "Virtual networks, subnets and security groups"
module: 4
position: 1
minutes: 30
objectives:
  - Plan a virtual network's address range and subnets
  - Explain public and private subnets, internet and NAT gateways
  - Use security groups and network ACLs
  - Design a standard three-tier network
skills: [cloud-networking-security]
sources:
  - title: "Amazon VPC User Guide"
    url: https://docs.aws.amazon.com/vpc/latest/userguide/what-is-amazon-vpc.html
  - title: "Amazon VPC: Security groups"
    url: https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html
  - title: "Amazon VPC: NAT gateways"
    url: https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html
---

## Why this matters

Every cloud resource with a network interface lives in a virtual network. Its design decides what the internet can reach, what can reach the internet, and how far an attacker could move. A good default design takes an hour to understand and protects you for years.

## The virtual network

A **VPC** (Virtual Private Cloud; called a VNet in Azure, a VPC network in Google Cloud) is your private network in a region, with an IP range you choose, written in CIDR notation, such as `10.0.0.0/16` (65,536 addresses).

- Choose a private range (10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16) that **doesn't overlap** with your office or other VPCs, in case you connect them later (lesson 4.3).
- Divide it into **subnets**, each in **one AZ**, such as `10.0.1.0/24` (256 addresses, of which the provider reserves a few).

## Public and private subnets

What makes a subnet public is its **route table**:

- **Public subnet:** has a route `0.0.0.0/0 → internet gateway`. Resources with public IPs can be reached from the internet (if security rules allow). Use it for load balancers and NAT gateways, not for servers or databases.
- **Private subnet:** no route to the internet gateway. Resources can't be reached from the internet. For outbound access (updates, external APIs), add a route `0.0.0.0/0 → NAT gateway` (in a public subnet), which lets private resources start connections out but blocks connections in. NAT gateways cost money per hour and per GB, so for some needs **VPC endpoints** (lesson 4.3) are cheaper.

## Security groups

A **security group** is a stateful firewall attached to each resource (instance, database, load balancer):

- It has **allow rules only**; everything else is denied.
- It's **stateful**: replies to allowed traffic are allowed automatically.
- Rules can refer to **other security groups** instead of IP addresses: "allow port 5432 from the app servers' security group". This keeps rules correct as instances come and go.

A three-tier example:

| Security group | Inbound rules |
| --- | --- |
| `alb-sg` (load balancer) | 443 from 0.0.0.0/0 (and ::/0 for IPv6); 80 from anywhere only to redirect to HTTPS |
| `app-sg` (app servers) | 8000 from `alb-sg` |
| `db-sg` (database) | 5432 from `app-sg` |

**Network ACLs** are optional, stateless allow/deny lists at the subnet level; they're useful as a coarse extra layer, but security groups do most of the work.

## The standard design

```text
VPC 10.0.0.0/16 (two AZs)
├── public subnets  10.0.0.0/24 (AZ a), 10.0.1.0/24 (AZ b): load balancer, NAT gateway(s)
├── private app     10.0.10.0/24 (AZ a), 10.0.11.0/24 (AZ b): app servers or containers
└── private data    10.0.20.0/24 (AZ a), 10.0.21.0/24 (AZ b): databases, caches
```

Only the load balancer is reachable from the internet. Administration happens through a session manager or VPN (lesson 4.3). Enable **flow logs** to record accepted and rejected connections for troubleshooting and security.

## Common mistakes

- **Everything in a public subnet** with public IPs.
- **Security groups open to 0.0.0.0/0** on SSH, RDP or database ports.
- **Overlapping IP ranges** that make later connections to the office or other VPCs impossible.
- **Subnets in one AZ only.**
- **Forgetting the NAT gateway's cost**, or deleting it and breaking updates for private servers.

## Try it

1. How many /24 subnets fit into a /16 VPC?
2. A private app server can't download updates. What do you check?

Possible answers: 1. 256. 2. Whether the private subnet's route table has `0.0.0.0/0` pointing to a working NAT gateway in a public subnet (or a VPC endpoint for the service), whether the security group allows outbound traffic (default: all outbound allowed), and whether network ACLs block return traffic.

## Summary

- A VPC is your private network in a region; plan non-overlapping CIDR ranges and subnets per AZ.
- Public subnets route to an internet gateway; private subnets don't, and use NAT for outbound access.
- Security groups are stateful allow-lists attached to resources and can reference each other.
- Standard design: public load balancer, private app tier, private data tier, across at least two AZs.

## Key terms

- **VPC / VNet:** A virtual private network in the cloud.
- **CIDR block:** An IP address range such as 10.0.0.0/16.
- **Internet gateway:** The VPC's connection to the internet.
- **NAT gateway:** Lets private resources make outbound connections without being reachable.
- **Security group:** A stateful, allow-only firewall for cloud resources.
- **Flow logs:** Records of network connections in a VPC.
