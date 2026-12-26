---
title: Virtual networking
module: 2
position: 2
minutes: 40
objectives:
  - Connect VMs with bridges, NAT and internal networks
  - Separate traffic with VLANs
  - Explain virtual switches
skills: [virtual-storage-networking]
sources:
  - title: "libvirt: Virtual networking"
    url: https://wiki.libvirt.org/VirtualNetworking.html
  - title: "Proxmox VE: Network configuration"
    url: https://pve.proxmox.com/wiki/Network_Configuration
  - title: "IEEE 802.1Q: Bridges and bridged networks (VLANs)"
    url: https://standards.ieee.org/ieee/802.1Q/10323/
---

## Why this matters

VMs are only useful if they can talk to each other and the outside world, safely. Each VM gets virtual network cards connected to **virtual switches** inside the host, which connect to physical networks. Choosing the right network mode decides whether a VM is reachable from the office, isolated in a lab, or separated from other tenants, and VLANs let one physical cable carry many isolated networks. Most virtualization outages and security incidents involving networks come from misconfigured virtual switches and VLANs.

## Network modes

| Mode | What happens | Use for |
|---|---|---|
| **Bridged** | The VM appears on the physical LAN with its own MAC and IP | Servers that others must reach |
| **NAT** | VMs share the host's IP; outbound works, inbound needs port forwarding | Desktops, labs needing internet |
| **Host-only / isolated** | VMs talk to each other and the host only | Labs, test networks (lesson 1.3 of Ethical Hacking) |
| **Internal / private** | VMs talk only to each other | Back-end tiers |
| **Routed / overlay** (VXLAN, NSX, OVN) | Software-defined networks across hosts | Multi-tenant clouds, large clusters |

On Linux/KVM, bridges are Linux bridges (`br0`) or Open vSwitch; VMware has standard and distributed vSwitches; Hyper-V has external, internal and private switches.

## How a virtual switch forwards

A virtual switch behaves like a physical Ethernet switch: it **learns** which MAC address lives on which port from the frames it sees, forwards known destinations to one port, and **floods** unknown ones. **VLAN tags** (IEEE 802.1Q) put ports into separate broadcast domains: a frame from VLAN 20 never reaches a port in VLAN 30 without a router. The example models a host's virtual switch with five VMs on two VLANs and an uplink trunk:

```python
class VSwitch:
    def __init__(self): self.ports, self.mac_table = {}, {}
    def connect(self, port, vlan, trunk=False): self.ports[port] = {"vlan": vlan, "trunk": trunk}
    def send(self, src_port, src_mac, dst_mac):
        vlan = self.ports[src_port]["vlan"]
        self.mac_table[(vlan, src_mac)] = src_port                                  # learn
        allowed = [p for p, cfg in self.ports.items() if p != src_port and (cfg["trunk"] or cfg["vlan"] == vlan)]
        if dst_mac != "ff:ff:ff:ff:ff:ff" and (vlan, dst_mac) in self.mac_table:
            out = [self.mac_table[(vlan, dst_mac)]]                                 # known: one port
        else:
            out = allowed                                                           # unknown or broadcast: flood within the VLAN
        return vlan, out
sw = VSwitch()
for port, vlan in [("web-01", 20), ("web-02", 20), ("db-01", 30), ("db-02", 30), ("backup", 30)]: sw.connect(port, vlan)
sw.connect("uplink (trunk to physical switch)", vlan=None, trunk=True)
macs = {p: f"52:54:00:00:00:{i:02x}" for i, p in enumerate(["web-01", "web-02", "db-01", "db-02", "backup"], 1)}
print("web-01 broadcasts ARP:", sw.send("web-01", macs["web-01"], "ff:ff:ff:ff:ff:ff"))
print("web-02 replies to web-01:", sw.send("web-02", macs["web-02"], macs["web-01"]))
print("db-01 broadcasts ARP:", sw.send("db-01", macs["db-01"], "ff:ff:ff:ff:ff:ff"))
print("web-01 tries to reach db-01 directly:", sw.send("web-01", macs["web-01"], macs["db-01"]))
print("learned MAC table:", {f"vlan {k[0]} {k[1][-5:]}": v for k, v in sw.mac_table.items()})
```

```text
web-01 broadcasts ARP: (20, ['web-02', 'uplink (trunk to physical switch)'])
web-02 replies to web-01: (20, ['web-01'])
db-01 broadcasts ARP: (30, ['db-02', 'backup', 'uplink (trunk to physical switch)'])
web-01 tries to reach db-01 directly: (20, ['web-02', 'uplink (trunk to physical switch)'])
learned MAC table: {'vlan 20 00:01': 'web-01', 'vlan 20 00:02': 'web-02', 'vlan 30 00:03': 'db-01'}
```

Broadcasts from web-01 reach only VLAN 20 (and the trunk to the physical network); once the switch has learned web-01's MAC, replies go to exactly one port. web-01 can't reach db-01 at layer 2 even though they're on the same host and switch: db-01 lives in VLAN 30, so the frame is flooded only within VLAN 20 and the uplink, where a router or firewall decides whether web servers may talk to databases. That's how virtual networks enforce tiers and tenants.

## Practical setup

- Separate traffic types onto different VLANs or physical NICs: VM traffic, **management**, **storage** (iSCSI/NFS/Ceph), **live migration**, and cluster heartbeats.
- Use **bonding/teaming** (two or more NICs) for redundancy and bandwidth.
- Enable jumbo frames end to end for storage networks if all devices support them.
- Apply **firewalls and security groups** at the virtual layer (Proxmox firewall, NSX distributed firewall, Hyper-V port ACLs).

## Common mistakes

- **Bridging lab VMs** onto production networks.
- **VLAN mismatches** between virtual and physical switch ports (VMs with no connectivity).
- **Management interfaces on the VM network.**
- **Single NIC hosts** with no redundancy.
- **MTU mismatches** on storage networks causing slow or broken I/O.

## Try it

A new VM on VLAN 40 has no network connectivity, while VMs on VLAN 20 on the same host work. List what you'd check.

Possible answer: whether VLAN 40 is allowed on the physical switch trunk port connected to the host's uplink; whether the virtual switch port group/bridge for the VM is tagged with VLAN 40 (and not untagged or a different ID); whether a gateway and DHCP exist for VLAN 40 on the network; the VM's IP configuration; and any firewall rules or security groups applied to the new port.

## Summary

- VMs connect through virtual switches in bridged, NAT, host-only, internal or overlay modes.
- Virtual switches learn MAC addresses and forward like physical switches; VLAN tags keep broadcast domains separate.
- Separate management, storage and migration traffic, use redundant NICs, consistent MTUs and virtual firewalls.

## Key terms

- **Virtual switch:** Software switch connecting VMs inside a host.
- **Bridged networking:** VMs appearing directly on the physical LAN.
- **VLAN:** A logically separate layer-2 network identified by a tag.
- **Trunk:** A link carrying several VLANs.
- **Overlay network:** A virtual network built over an underlying IP network (e.g. VXLAN).
