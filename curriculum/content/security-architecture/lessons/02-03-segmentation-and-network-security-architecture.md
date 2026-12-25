---
title: Segmentation and network security architecture
module: 2
position: 3
minutes: 40
objectives:
  - Design zones and conduits
  - Use micro-segmentation
  - Secure remote and partner connectivity
skills: [security-architecture-design]
sources:
  - title: "NIST SP 800-215: Guide to a secure enterprise network landscape"
    url: https://csrc.nist.gov/pubs/sp/800/215/final
  - title: "ISA/IEC 62443: zones and conduits"
    url: https://www.isa.org/standards-and-publications/isa-standards/isa-iec-62443-series-of-standards
  - title: "CISA: Layering network security through segmentation"
    url: https://www.cisa.gov/resources-tools/resources/layering-network-security-through-segmentation
---

## Why this matters

In almost every large ransomware or data-theft incident, attackers move from their first foothold (often a single laptop or an exposed server) to the systems that matter. **Segmentation** limits where they can go: if a workstation can't reach the database servers' management ports, the compromised laptop doesn't become a compromised data centre. Good network architecture also makes monitoring easier, because legitimate traffic between zones is known.

## Zones and conduits

Group systems into **zones** with similar trust and protection needs, and allow communication only through defined **conduits** (specific flows, protocols and ports, through enforcement points):

| Zone | Contents | Typical rules |
|---|---|---|
| Internet edge / DMZ | Load balancers, WAF, reverse proxies | Inbound only to published services; no direct access to internal zones |
| User | Workstations, Wi-Fi | Outbound internet via proxy; access apps via app tier, never management ports |
| Application | App servers, APIs | Inbound from edge and users on app ports; outbound to data zone only |
| Data | Databases, file stores | Inbound only from specific app servers on DB ports |
| Management | Admin jump hosts, PAWs, monitoring | Only zone allowed to SSH/RDP/WinRM into servers |
| Identity (tier 0) | Domain controllers, IdP, PKI, KMS | Tightly restricted; admin only from tier-0 PAWs |
| OT / devices | Medical devices, industrial controllers, IoT | Isolated; only required flows; often one-way data out |

Enforce with firewalls, cloud security groups, Kubernetes network policies, and host firewalls. Default **deny** between zones.

## Checking flows against policy

Flow logs (NetFlow, VPC flow logs, firewall logs) show what actually communicates; compare them with the intended policy:

```python
policy = {  # (source zone, destination zone): allowed destination ports
    ("internet", "dmz"): {443},
    ("dmz", "app"): {8443},
    ("user", "app"): {443},
    ("app", "data"): {5432},
    ("mgmt", "app"): {22},
    ("mgmt", "data"): {22},
}
zones = {"203.0.113.9": "internet", "10.0.1.10": "dmz", "10.1.0.25": "user", "10.1.0.77": "user",
         "10.2.0.5": "app", "10.2.0.6": "app", "10.3.0.8": "data", "10.9.0.2": "mgmt"}
flows = [  # src, dst, port, connections observed in 24 h
    ("203.0.113.9", "10.0.1.10", 443, 92000), ("10.0.1.10", "10.2.0.5", 8443, 88000), ("10.2.0.5", "10.3.0.8", 5432, 410000),
    ("10.1.0.25", "10.2.0.6", 443, 3100), ("10.9.0.2", "10.2.0.5", 22, 14),
    ("10.1.0.77", "10.3.0.8", 5432, 2600),       # a workstation talking straight to the database
    ("10.1.0.25", "10.2.0.6", 445, 40),          # SMB from user zone to app server
    ("10.2.0.6", "10.2.0.5", 22, 9),             # app server SSH-ing to another app server
]
for src, dst, port, n in flows:
    zs, zd = zones[src], zones[dst]
    ok = zs == zd and port in {443, 8443} or port in policy.get((zs, zd), set())
    if not ok:
        print(f"VIOLATION {src} ({zs}) -> {dst} ({zd}) port {port}: {n} connections")
print("\nall other flows match the segmentation policy")
```

```text
VIOLATION 10.1.0.77 (user) -> 10.3.0.8 (data) port 5432: 2600 connections
VIOLATION 10.1.0.25 (user) -> 10.2.0.6 (app) port 445: 40 connections
VIOLATION 10.2.0.6 (app) -> 10.2.0.5 (app) port 22: 9 connections

all other flows match the segmentation policy
```

Each violation is either a missing rule to fix (a reporting tool on a workstation connecting directly to the database should go through an API or a BI server), a sign of lateral movement (SSH between app servers, SMB from workstations), or a gap in the policy itself. Start with visibility, then tighten.

## Micro-segmentation

Beyond coarse zones, **micro-segmentation** restricts traffic per workload or application (for example only the orders service may talk to the orders database), using host-based firewalls, cloud security groups referencing other groups, Kubernetes network policies or service meshes with mTLS and identity-based authorisation. It's the network side of zero trust. Introduce it gradually: observe flows, define application-level policies, enforce in monitoring mode, then block.

## Remote and partner access

- Replace broad VPN access with identity-aware access to specific applications (lesson 2.2).
- Give suppliers access only to the systems they support, time-limited, through a bastion or ZTNA, with session recording for sensitive systems.
- Separate guest Wi-Fi from internal networks completely.
- For site-to-site connections with partners, filter to required systems and protocols on both sides.

## Common mistakes

- **Flat networks** where any workstation reaches any server.
- **"Allow any" rules** added during troubleshooting and never removed.
- **Management ports open** from user networks.
- **Supplier VPNs** with full network access.
- **Segmentation without monitoring**, so violations go unnoticed.

## Try it

A manufacturer's office and factory networks are connected, and engineers use their office laptops to program PLCs. Propose a segmentation design.

Possible answer: separate IT and OT with an industrial DMZ (Purdue model, IoT course lesson 6.2); engineering workstations dedicated to OT in the OT zone (not office laptops), accessed via a jump host in the industrial DMZ with MFA and session recording; only required flows from OT to IT (historian data replicated to the DMZ, not direct queries into PLCs); vendors access through the same jump host, time-limited; PLC zones further divided by production line; flow monitoring with an OT-aware tool; default deny.

## Summary

- Group systems into zones with similar trust and allow only defined conduits, with default deny; protect management and identity zones especially.
- Compare actual flows with policy to find gaps and signs of lateral movement; tighten gradually.
- Use micro-segmentation for workload-level control and identity-aware, least-privilege remote and partner access.

## Key terms

- **Segmentation:** Dividing a network into zones with controlled communication.
- **Zone / conduit:** A group of similar-trust systems / an allowed communication path.
- **East–west traffic:** Traffic between systems inside a network.
- **Micro-segmentation:** Fine-grained, per-workload network control.
- **Flow logs:** Records of network connections.
- **Bastion host:** A hardened jump server for administrative access.
