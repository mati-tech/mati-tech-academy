---
title: VLANs and trunks
module: 2
position: 1
minutes: 30
objectives:
  - Create VLANs and assign access ports
  - Configure 802.1Q trunks and the native VLAN
  - Verify and troubleshoot VLAN membership
skills: [lan-switching, switching-routing]
sources:
  - title: "IEEE 802.1Q: Bridges and Bridged Networks"
    url: https://standards.ieee.org/ieee/802.1Q/10323/
  - title: "Cisco: Configure VLANs on Catalyst switches"
    url: https://www.cisco.com/c/en/us/support/docs/lan-switching/vlan/10023-3.html
---

## Why this matters

VLANs split one physical switch network into separate logical networks: staff, guests, phones, cameras. They limit broadcasts, separate traffic for security and let one cable carry many networks between switches. Nearly every network you'll touch uses them.

## What a VLAN is

A VLAN is a **broadcast domain** defined in software. Devices in VLAN 10 can't talk directly to devices in VLAN 20, even on the same switch; traffic between them must be **routed** (lesson 3.2). Each VLAN normally maps to one IP subnet.

- **Access port:** belongs to one VLAN; the connected device doesn't know about VLANs.
- **Trunk port:** carries many VLANs between switches (or to routers, servers, APs), adding an **802.1Q tag** (4 bytes with a 12-bit VLAN ID, 1–4094) to each frame.
- **Native VLAN:** frames in this VLAN cross the trunk untagged (default VLAN 1).
- **Voice VLAN:** an access port can carry a data VLAN untagged plus a tagged voice VLAN for an IP phone, with the PC plugged into the phone.

## Configuration

```text
vlan 10
 name STAFF
vlan 20
 name GUEST
vlan 30
 name VOICE
vlan 99
 name MGMT
vlan 999
 name PARKING                       ! unused ports go here

interface range gi1/0/1 - 24
 switchport mode access
 switchport access vlan 10
 switchport voice vlan 30
 spanning-tree portfast

interface gi1/0/48
 description Trunk to DIST1
 switchport mode trunk
 switchport trunk native vlan 999      ! not VLAN 1, unused
 switchport trunk allowed vlan 10,20,30,99
 switchport nonegotiate                ! disable DTP auto-negotiation
```

## Verification

```text
show vlan brief                  ! VLANs and their access ports
show interfaces trunk            ! trunk ports, native VLAN, allowed and active VLANs
show interfaces gi1/0/5 switchport
show mac address-table vlan 10
```

## Troubleshooting VLANs

| Symptom | Likely cause |
| --- | --- |
| PC gets no IP / wrong subnet | Port in wrong VLAN, VLAN not created on the switch |
| Works on one switch, not across switches | VLAN not allowed on the trunk, or not created on the far switch |
| "Native VLAN mismatch" CDP messages | Different native VLANs at each end of a trunk |
| Trunk not forming | One side access, other trunk; DTP disabled on one side only |
| Intermittent issues after adding switch | VTP overwrote the VLAN database (use VTP transparent or off) |

## Security notes

- Don't use VLAN 1 for anything; change the native VLAN to an unused one, shut down unused ports and put them in a parking VLAN.
- Disable DTP (`switchport nonegotiate`, explicit modes) to stop **switch spoofing**; non-default native VLANs prevent **double-tagging** VLAN hopping.
- Prune trunks to the VLANs they need.

## Common mistakes

- **Creating the VLAN on one switch only.**
- **Forgetting the allowed list** when adding a new VLAN (`switchport trunk allowed vlan add 40`, not without `add`, which replaces the list!).
- **Leaving ports in VLAN 1** and enabled.

## Try it

A new VLAN 40 for cameras works on SW1 but cameras on SW2 can't reach the recorder on SW1. The trunk between them is up. What do you check?

Possible answer: That VLAN 40 exists on SW2 (`show vlan brief`) and that it's allowed and active on the trunk at both ends (`show interfaces trunk`); add it with `switchport trunk allowed vlan add 40`; confirm the camera ports are access ports in VLAN 40.

## Summary

- VLANs are separate broadcast domains, usually one subnet each; routing connects them.
- Access ports carry one VLAN; trunks carry many with 802.1Q tags; set an unused native VLAN.
- Verify with show vlan and show interfaces trunk; disable DTP, prune trunks and park unused ports.

## Key terms

- **VLAN:** Virtual LAN, a logical broadcast domain.
- **802.1Q:** The VLAN tagging standard.
- **Trunk:** A link carrying multiple VLANs.
- **Native VLAN:** The untagged VLAN on a trunk.
- **DTP:** Cisco's trunk negotiation protocol, usually disabled.
