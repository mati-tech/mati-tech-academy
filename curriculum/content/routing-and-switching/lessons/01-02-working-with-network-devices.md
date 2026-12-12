---
title: Working with network devices
module: 1
position: 2
minutes: 30
objectives:
  - Navigate CLI modes and configure basic device settings
  - Save, back up and restore configurations
  - Secure management access with SSH and local users
skills: [network-device-operations, switching-routing]
sources:
  - title: "Cisco Packet Tracer"
    url: https://www.netacad.com/cisco-packet-tracer
  - title: "FRRouting: VTY shell"
    url: https://docs.frrouting.org/en/latest/vtysh.html
  - title: "Cisco: IOS configuration fundamentals"
    url: https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/fundamentals/configuration/xe-16/fundamentals-xe-16-book.html
---

## Why this matters

Network engineers spend their days in device command lines. Knowing how to move between modes, change settings safely, save them, and lock down who can log in is the base for everything in this course.

## Practising without hardware

- **Cisco Packet Tracer** (free with a Cisco Networking Academy account): simulated Cisco switches and routers, ideal for CCNA-style labs.
- **GNS3 / EVE-NG / Cisco CML:** emulate real device images.
- **containerlab with FRRouting:** open-source routers in Linux containers; FRR's `vtysh` uses a Cisco-like syntax, so the commands in this course mostly carry over.

This course shows Cisco IOS syntax (the most common in exams and jobs); other vendors (Juniper Junos, Arista EOS, MikroTik) differ in syntax but not concepts.

## CLI modes

```text
Switch>                          user EXEC: limited show commands
Switch> enable
Switch#                          privileged EXEC: all show/debug, copy, reload
Switch# configure terminal
Switch(config)#                  global configuration
Switch(config)# interface gigabitEthernet0/1
Switch(config-if)#               interface configuration
Switch(config-if)# end           back to privileged EXEC
```

Helpers: `?` lists options, **Tab** completes, abbreviations work (`conf t`, `sh ip int br`), `do` runs EXEC commands from config mode (`do show run`), `no` removes a setting.

## Basic configuration

```text
hostname SW1-FLOOR2
no ip domain-lookup                      ! don't try to resolve typos as hostnames
banner motd # Authorised access only #
interface vlan 10
 ip address 10.10.10.11 255.255.255.0    ! management address on a switch
 no shutdown
ip default-gateway 10.10.10.1
interface gigabitEthernet0/1
 description Uplink to DIST1
```

Useful show commands: `show running-config`, `show ip interface brief`, `show interfaces status`, `show version`, `show mac address-table`, `show cdp neighbors` / `show lldp neighbors` (discover connected devices).

## Saving and backing up

- **running-config** lives in RAM (active now); **startup-config** in NVRAM (loaded at boot).
- `copy running-config startup-config` (or `write memory`) saves. Unsaved changes are lost on reload, which is also a safety net: `reload in 10` before risky remote changes, `reload cancel` once it works.
- Back up off the device: `copy running-config tftp:` / `scp:`, or automated tools (Oxidized, RANCID, Ansible; module 6).
- Upgrades: check the image, copy it to flash, set the boot variable, reload in a maintenance window.

## Securing management access

```text
enable secret <strong-password>                    ! hashed privileged password
username admin privilege 15 secret <strong-password>
ip domain-name example.local
crypto key generate rsa modulus 2048
ip ssh version 2
line vty 0 15
 login local
 transport input ssh                              ! no Telnet: it's unencrypted
 exec-timeout 10 0
 access-class MGMT-ONLY in                        ! only admin subnets may connect
line console 0
 login local
service password-encryption
```

In organisations, use **AAA with TACACS+ or RADIUS** (central accounts and command logging), a separate **management network**, NTP for correct timestamps, and syslog to a central server.

## Common mistakes

- **Forgetting to save** and losing changes at the next power cut.
- **Locking yourself out** remotely with an ACL or interface change (use `reload in`).
- **Leaving Telnet enabled** or default passwords.
- **Configuring the wrong device** because hostnames weren't set.

## Try it

Write the commands to give a new switch the hostname `SW-LAB`, a management IP 192.168.99.10/24 on VLAN 99 with gateway .1, and SSH-only access for a local user.

Possible answer: `hostname SW-LAB`, `interface vlan 99`, `ip address 192.168.99.10 255.255.255.0`, `no shutdown`, `ip default-gateway 192.168.99.1`, `ip domain-name lab.local`, `username netadmin privilege 15 secret <password>`, `crypto key generate rsa modulus 2048`, `ip ssh version 2`, `line vty 0 15`, `login local`, `transport input ssh`, then `copy run start`.

## Summary

- Practise in Packet Tracer, GNS3 or containerlab with FRR; Cisco-style syntax is widespread.
- Move between user EXEC, privileged EXEC and configuration modes; use show commands to verify.
- Save running-config to startup-config, back up off-device, and secure access with SSH, local or AAA users and management ACLs.

## Key terms

- **Running-config / startup-config:** Active and saved configurations.
- **Privileged EXEC:** Mode for full show, copy and reload commands.
- **VTY lines:** Virtual terminals for remote access.
- **AAA:** Authentication, authorisation and accounting.
- **CDP / LLDP:** Protocols that discover neighbouring devices.
