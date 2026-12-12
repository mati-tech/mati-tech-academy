---
title: "Private access: bastions, VPNs and endpoints"
module: 4
position: 3
minutes: 25
objectives:
  - Reach private servers without opening SSH to the internet
  - Connect an office or another VPC to a cloud network
  - Use VPC endpoints to reach cloud services privately
  - Choose the right connectivity option
skills: [cloud-networking-security]
sources:
  - title: "AWS Systems Manager: Session Manager"
    url: https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html
  - title: "AWS Site-to-Site VPN User Guide"
    url: https://docs.aws.amazon.com/vpn/latest/s2svpn/VPC_VPN.html
  - title: "Amazon VPC: Gateway endpoints"
    url: https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html
---

## Why this matters

Private subnets keep servers safe from the internet, but administrators still need to log in, offices need to reach internal systems, and private servers need to call cloud services such as object storage. Doing this without punching holes in your design is a core cloud skill.

## Reaching private servers

| Option | How it works | Notes |
| --- | --- | --- |
| **Session manager** (AWS Systems Manager Session Manager, Azure Bastion, Google IAP TCP forwarding) | You open a shell through the provider's API; an agent on the server connects outward | No inbound ports; access controlled by IAM with MFA; sessions can be logged. The best default. |
| **Bastion host** | A hardened small VM in a public subnet; you SSH to it, then to private servers | Classic approach; must be patched, locked to known IPs and monitored |
| **Client VPN** | Admin laptops join the VPC network over a VPN | Good for teams with many internal tools |

With Session Manager and the AWS CLI's plugin:

```bash
aws ssm start-session --target i-0123456789abcdef0
```

The instance needs the SSM agent (pre-installed on many images), an IAM role allowing Systems Manager, and outbound access to the service (through NAT or VPC endpoints).

## Connecting networks

- **Site-to-site VPN:** an encrypted IPsec tunnel between your office router or firewall and the cloud network, over the internet. Quick to set up; bandwidth and latency depend on the internet.
- **Dedicated connections** (AWS Direct Connect, Azure ExpressRoute, Google Cloud Interconnect): private lines from your data centre to the provider. Predictable performance, higher cost and lead time.
- **VPC peering:** connects two VPCs directly (non-transitive: A–B and B–C doesn't give A–C).
- **Transit gateways / hubs:** a central router connecting many VPCs and VPNs.

All require **non-overlapping IP ranges** (lesson 4.1) and security groups that allow the traffic.

## VPC endpoints

Private servers often need cloud services: object storage, secrets managers, container registries. Without help, that traffic goes through a NAT gateway to the services' public addresses. **VPC endpoints** keep it inside the provider's network:

- **Gateway endpoints** (for Amazon S3 and DynamoDB): a route table entry, no extra hourly charge.
- **Interface endpoints** (PrivateLink): a private IP in your subnet for a service; charged per hour and per GB.

Benefits: no internet path, lower NAT costs, and **endpoint policies** that limit which buckets or resources can be reached, which helps against data exfiltration.

## Choosing

- Admin shell access → session manager.
- A team needs internal web tools → client VPN or an identity-aware proxy.
- Office network ↔ cloud → site-to-site VPN; dedicated connection when bandwidth or reliability demands it.
- Private servers → object storage → gateway endpoint.

## Common mistakes

- **Opening SSH or RDP to the internet** "temporarily".
- **An unpatched, permanently open bastion.**
- **Overlapping ranges** discovered when connecting networks.
- **Paying for heavy NAT traffic** to object storage that a free gateway endpoint could carry.

## Try it

Private app servers upload 2 TB per month to object storage through a NAT gateway, and admins SSH through a bastion open to 0.0.0.0/0. Suggest two improvements.

Possible answer: add a gateway endpoint for object storage so uploads bypass the NAT gateway (lower cost, no internet path, with an endpoint policy limited to the app's bucket); replace the bastion with a session manager (no inbound ports, IAM with MFA, logged sessions), or at least restrict the bastion to known IPs and patch it.

## Summary

- Prefer session managers to bastions; never expose SSH/RDP widely.
- Site-to-site VPN, dedicated links, peering and transit hubs connect networks; plan IP ranges.
- VPC endpoints reach cloud services privately and can cut NAT costs.

## Key terms

- **Session manager:** Provider-based shell access without inbound ports.
- **Bastion host:** A hardened jump server for reaching private machines.
- **Site-to-site VPN:** An encrypted tunnel between two networks.
- **VPC peering:** A direct connection between two VPCs.
- **VPC endpoint:** A private connection from a VPC to a cloud service.
