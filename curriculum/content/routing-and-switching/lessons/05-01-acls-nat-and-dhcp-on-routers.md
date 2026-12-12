---
title: ACLs, NAT and DHCP on routers
module: 5
position: 1
minutes: 30
objectives:
  - Write standard and extended ACLs
  - Configure PAT and static NAT
  - Run DHCP and DHCP relay on routers
skills: [network-device-operations, ip-routing]
sources:
  - title: "Cisco: Configure commonly used IP ACLs"
    url: https://www.cisco.com/c/en/us/support/docs/ip/access-lists/26448-ACLsamples.html
  - title: "RFC 3022: Traditional IP Network Address Translator"
    url: https://www.rfc-editor.org/rfc/rfc3022
  - title: "Cisco: Configuring the Cisco IOS DHCP server"
    url: https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/ipaddr_dhcp/configuration/xe-16/dhcp-xe-16-book/config-dhcp-server.html
---

## Why this matters

Routers and layer 3 switches do more than forward packets: they filter traffic between segments (guests can't reach servers), translate private addresses to share one public IP, and hand out addresses. These services appear in nearly every branch office configuration.

## Access control lists

An ACL is an ordered list of permit/deny rules, checked **top down**, first match wins, with an **implicit deny all** at the end.

- **Standard** ACLs match only the source address: place them **close to the destination**.
- **Extended** ACLs match protocol, source, destination and ports: place them **close to the source**.
- Apply to an interface **in** or **out**; one ACL per interface, direction and protocol.
- Wildcard masks are inverted masks: /24 → `0.0.0.255`.

```text
ip access-list extended GUEST-IN
 remark Guests may use DNS and the web, nothing internal
 permit udp 10.1.20.0 0.0.0.255 host 10.0.0.53 eq 53
 deny   ip 10.1.20.0 0.0.0.255 10.0.0.0 0.255.255.255
 permit tcp 10.1.20.0 0.0.0.255 any eq 80
 permit tcp 10.1.20.0 0.0.0.255 any eq 443
 permit udp 10.1.20.0 0.0.0.255 any eq 443           ! HTTP/3 (QUIC)
 deny   ip any any log
interface vlan 20
 ip access-group GUEST-IN in

ip access-list standard MGMT-ONLY
 permit 10.1.99.0 0.0.0.255
line vty 0 15
 access-class MGMT-ONLY in
```

Check hit counts with `show access-lists`. Order matters: put specific rules before general ones, and edit named ACLs by sequence number. ACLs are stateless; for stateful filtering use a firewall (or reflexive/zone-based features).

## NAT

NAT translates private addresses to public ones at the edge.

- **PAT (NAT overload):** many inside hosts share one public IP, distinguished by port. The standard for internet access.
- **Static NAT:** one-to-one mapping, or a port forward, to publish an inside server.

```text
interface gi0/0
 ip nat outside                          ! towards the ISP
interface gi0/1
 ip nat inside
ip access-list standard NAT-INSIDE
 permit 10.0.0.0 0.255.255.255
ip nat inside source list NAT-INSIDE interface gi0/0 overload
ip nat inside source static tcp 10.1.50.10 443 203.0.113.10 443
```

Verify: `show ip nat translations`, `show ip nat statistics`. Terms: inside local (private), inside global (public) addresses.

## DHCP on routers

```text
ip dhcp excluded-address 10.2.10.1 10.2.10.20      ! gateway and static devices
ip dhcp pool BRANCH-STAFF
 network 10.2.10.0 255.255.255.0
 default-router 10.2.10.1
 dns-server 10.0.0.53
 domain-name example.local
 lease 1
```

In larger networks, a central DHCP server (Windows, Kea, Infoblox) serves all subnets; each gateway relays requests with `ip helper-address 10.0.0.67` (DHCP uses broadcasts, which routers don't forward). Verify with `show ip dhcp binding`, `show ip dhcp pool`.

## Common mistakes

- **Forgetting the implicit deny**, blocking everything not permitted (including routing protocols).
- **Wrong direction** (in vs out) or interface.
- **Swapping inside and outside** NAT interfaces.
- **Not excluding static addresses** from DHCP pools, causing conflicts.

## Try it

Write an extended ACL for the staff VLAN (10.1.10.0/24) that blocks access to the HR server 10.0.5.20 except from the HR subnet 10.1.15.0/24, permitting everything else. Where do you apply it?

Possible answer: Since staff shouldn't reach it at all: `ip access-list extended STAFF-IN`, `deny ip 10.1.10.0 0.0.0.255 host 10.0.5.20`, `permit ip any any`, applied inbound on interface vlan 10 (close to the source). HR traffic from 10.1.15.0/24 enters on a different VLAN and is unaffected. (Alternatively, an ACL outbound towards the server: permit 10.1.15.0/24 to the host, deny others to the host, permit any.)

## Summary

- ACLs filter top down with an implicit deny; extended near the source, standard near the destination.
- PAT shares one public IP; static NAT publishes servers; mark inside and outside interfaces.
- Routers can serve DHCP or relay to a central server with ip helper-address.

## Key terms

- **ACL:** Access control list.
- **Wildcard mask:** Inverted mask used in ACLs.
- **PAT:** Port address translation (NAT overload).
- **Static NAT:** A fixed one-to-one translation.
- **DHCP relay (ip helper-address):** Forwarding DHCP broadcasts to a server.
