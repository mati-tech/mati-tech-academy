---
title: Monitoring and network automation
module: 6
position: 2
minutes: 30
objectives:
  - Collect SNMP, syslog and flow data
  - Back up configurations automatically
  - Automate device tasks with Python and APIs
skills: [network-device-operations]
sources:
  - title: "Netmiko"
    url: https://github.com/ktbyers/netmiko
  - title: "RFC 8040: RESTCONF Protocol"
    url: https://www.rfc-editor.org/rfc/rfc8040
  - title: "Ansible: Network automation"
    url: https://docs.ansible.com/ansible/latest/network/index.html
---

## Why this matters

Nobody can log in to 300 switches every morning. Monitoring tells you about problems before users do, and automation applies changes consistently across many devices, backs up every configuration nightly and checks for drift. Network engineering jobs increasingly ask for Python and automation skills.

## Monitoring

| Source | What it gives | Tools |
| --- | --- | --- |
| **SNMP** (v3) | Interface counters, CPU, memory, status; traps on events | LibreNMS, Zabbix, PRTG, SolarWinds, Prometheus snmp_exporter |
| **Syslog** | Event messages: link up/down, STP changes, neighbour changes, logins | Graylog, Elastic, Loki, a SIEM |
| **Flow data** (NetFlow, IPFIX, sFlow) | Who talks to whom, how much | ntopng, ElastiFlow, Kentik |
| **Streaming telemetry** (gNMI, model-driven) | Push-based, high-frequency structured data | Telegraf, Prometheus, vendor tools |
| **Synthetic tests** | Ping, DNS, HTTP checks from probes | Smokeping, ThousandEyes |

Alert on what matters (interface down on uplinks, high utilisation, errors, BGP/OSPF neighbour changes, device unreachable, high CPU) and use NTP everywhere so events line up.

## Configuration management

- **Automatic backups** nightly with **Oxidized** or **RANCID** into Git: see what changed and when.
- **Source of truth:** NetBox (IPAM and DCIM) describes intended devices, interfaces, VLANs and addresses.
- **Templates** (Jinja2) generate configurations from that data, so every access switch follows the standard.
- **Compliance checks** compare running configs against rules (SSH only, NTP servers set, no "public" SNMP).

## Python automation

Libraries: **Netmiko** (SSH to many vendors' CLIs), **NAPALM** (vendor-neutral getters and config replace), **Nornir** (parallel tasks), **ncclient** (NETCONF), **requests** (RESTCONF and vendor REST APIs), and **Ansible** network modules for playbook-style automation.

A typical Netmiko script (needs real devices):

```text
from netmiko import ConnectHandler
device = {"device_type": "cisco_ios", "host": "10.1.99.11", "username": "netops", "password": os.environ["NET_PASS"]}
with ConnectHandler(**device) as conn:
    output = conn.send_command("show ip interface brief")
```

The part you'll write most is **parsing and checking output**. This runs on sample output:

```python
sample = """Interface              IP-Address      OK? Method Status                Protocol
Vlan10                 10.1.10.1       YES NVRAM  up                    up
Vlan20                 10.1.20.1       YES NVRAM  up                    down
GigabitEthernet1/0/1   unassigned      YES unset  up                    up
GigabitEthernet1/0/47  unassigned      YES unset  administratively down down
GigabitEthernet1/0/48  10.255.0.5      YES NVRAM  down                  down"""

problems = []
for line in sample.splitlines()[1:]:
    name, ip, _, _, *rest = line.split()
    status, protocol = " ".join(rest[:-1]), rest[-1]
    if status == "administratively down":
        continue                      # shut down on purpose
    if status != "up" or protocol != "up":
        problems.append(f"{name} ({ip}): status {status}, protocol {protocol}")

print(f"{len(problems)} interface(s) need attention:")
for p in problems:
    print(" -", p)
```

```text
2 interface(s) need attention:
 - Vlan20 (10.1.20.1): status up, protocol down
 - GigabitEthernet1/0/48 (10.255.0.5): status down, protocol down
```

Parsers such as TextFSM/ntc-templates or Genie turn CLI output into structured data for you, and APIs (RESTCONF/NETCONF with YANG models, vendor REST APIs) return JSON/XML directly.

## Safe automation

- Start with **read-only** tasks (inventory, backups, compliance), then changes.
- Test in a lab (containerlab, CML), use **dry runs** and diffs, change small batches first.
- Keep credentials in a vault or environment variables, never in scripts or Git.
- Put scripts and templates in Git with code review, and run them from a CI pipeline.

## Common mistakes

- **Pushing a change to every device at once** without testing.
- **Hard-coded passwords** in scripts.
- **Fragile screen-scraping** without handling different software versions.
- **Monitoring everything and alerting on all of it**, so alerts get ignored.

## Try it

Name three automation tasks you'd introduce first in a network of 100 switches, and why.

Possible answer: Nightly config backups to Git (Oxidized) for change history and recovery; an inventory/compliance script checking software versions, NTP, SSH-only and SNMPv3 across all devices (read-only, safe); and templated VLAN deployment from NetBox for consistent changes. Together with SNMP/syslog monitoring and alerts on uplinks and routing neighbours.

## Summary

- Monitor with SNMPv3, syslog, flow data, telemetry and synthetic checks; alert on what matters.
- Back up configs into Git, keep a source of truth, generate configs from templates and check compliance.
- Automate with Python (Netmiko, NAPALM, Nornir), APIs and Ansible, starting read-only and testing changes safely.

## Key terms

- **SNMPv3:** Secure version of the Simple Network Management Protocol.
- **NetFlow / IPFIX:** Traffic flow records.
- **Source of truth:** The system describing the intended network (for example NetBox).
- **Netmiko / NAPALM:** Python network automation libraries.
- **RESTCONF / NETCONF:** APIs for configuring devices using YANG models.
