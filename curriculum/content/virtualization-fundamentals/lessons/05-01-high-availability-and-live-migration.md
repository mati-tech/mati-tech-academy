---
title: High availability and live migration
module: 5
position: 1
minutes: 40
objectives:
  - Explain live migration
  - Configure high availability
  - Plan maintenance without downtime
skills: [virtual-infrastructure-operations]
sources:
  - title: "Clark et al.: Live migration of virtual machines (NSDI 2005)"
    url: https://www.usenix.org/conference/nsdi-05/live-migration-virtual-machines
  - title: "QEMU documentation: Migration"
    url: https://www.qemu.org/docs/master/devel/migration/main.html
  - title: "Proxmox VE: High availability"
    url: https://pve.proxmox.com/wiki/High_Availability
---

## Why this matters

Hosts need firmware updates, kernel patches and hardware repairs, and sometimes they simply fail. Virtualization makes both survivable: **live migration** moves a running VM to another host with a pause users don't notice, so hosts can be maintained during working hours; **high availability** (HA) restarts VMs automatically on other hosts when one fails. Together they're the main reason organisations virtualize critical servers.

## How live migration works

The classic **pre-copy** method (Clark et al., 2005), used by KVM, vMotion and Hyper-V:

1. Copy all of the VM's memory to the destination while it keeps running.
2. Pages the guest wrote during the copy ("dirty pages") are copied again, in rounds; each round should be smaller.
3. When the remaining dirty memory is small enough, **pause** the VM briefly, copy the last pages and CPU state, and resume it on the destination (**stop-and-copy**, typically milliseconds to a second).
4. The network announces the VM's new location (gratuitous ARP); storage must be shared or migrated too.

If the guest dirties memory faster than the network can copy it, rounds never shrink: the hypervisor then throttles the guest's CPU (auto-converge) or uses **post-copy** (switch first, fetch pages on demand).

## Simulating pre-copy

The example migrates a 16 GiB VM over 10 and 25 Gbit/s networks for guests with different write rates, and reports rounds, total time and downtime:

```python
def migrate(mem_gib, dirty_gib_s, link_gbit, max_downtime_ms=300, max_rounds=30):
    bw = link_gbit / 8 * 0.9                                     # GiB/s usable (approx.)
    to_send, total_s, rounds = mem_gib, 0.0, 0
    while rounds < max_rounds:
        t = to_send / bw; total_s += t; rounds += 1
        dirtied = min(mem_gib, dirty_gib_s * t)                  # written while we copied
        if dirtied / bw * 1000 <= max_downtime_ms:
            return rounds, total_s + dirtied / bw, dirtied / bw * 1000, "converged"
        if dirtied >= to_send: break                             # not shrinking
        to_send = dirtied
    return rounds, total_s, None, "does not converge: throttle the guest (auto-converge) or use post-copy"
for name, dirty in [("idle web server", 0.05), ("busy app server", 0.4), ("in-memory database", 1.5)]:
    for link in (10, 25):
        rounds, total, down, status = migrate(16, dirty, link)
        dt = f"downtime {down:.0f} ms" if down is not None else ""
        print(f"{name:20} {link:2d} Gbit/s: {rounds:2d} rounds, {total:5.1f} s total, {dt:16} {status}")
```

```text
idle web server      10 Gbit/s:  2 rounds,  14.9 s total, downtime 28 ms   converged
idle web server      25 Gbit/s:  1 rounds,   5.8 s total, downtime 101 ms  converged
busy app server      10 Gbit/s:  4 rounds,  21.9 s total, downtime 227 ms  converged
busy app server      25 Gbit/s:  2 rounds,   6.6 s total, downtime 115 ms  converged
in-memory database   10 Gbit/s:  1 rounds,  14.2 s total,                  does not converge: throttle the guest (auto-converge) or use post-copy
in-memory database   25 Gbit/s:  5 rounds,  11.9 s total, downtime 245 ms  converged
```

Idle and moderately busy VMs migrate within about 20 seconds (faster on 25 Gbit/s), with downtime well below a second. The busy in-memory database dirties memory faster than a 10 Gbit/s link can copy it, so pre-copy never converges; on 25 Gbit/s it converges, needing more rounds. That's why migration networks should be fast and dedicated, why databases are migrated during quiet periods, and why hypervisors offer auto-converge and post-copy.

## High availability

- The cluster monitors hosts (heartbeats, storage heartbeats); if a host stops responding and quorum confirms it (lesson 3.3), its VMs are **restarted** on other hosts. This is a restart, not a seamless move: the VMs' applications see a crash and reboot, so downtime is minutes.
- **Fencing** makes sure the failed host is really off (power off via IPMI, watchdog) before VMs restart elsewhere, so the same VM never runs twice on shared storage.
- **Restart priorities** bring domain controllers and databases up before application servers.
- **Fault tolerance** (VMware FT) runs a live shadow copy for zero downtime, at high cost; application-level clustering (database replication, load-balanced web servers) is often the better answer for the most critical services.

## Planned maintenance

Put the host in **maintenance mode**: the platform live-migrates all VMs away (respecting affinity rules), you patch or repair, then bring it back and rebalance. Do one host at a time and keep enough capacity (N+1) for the rest of the cluster.

## Common mistakes

- **Migration over the VM or management network** with no bandwidth guarantees.
- **Expecting HA to be zero-downtime.**
- **No fencing**, risking split brain and disk corruption.
- **Local-only storage** for VMs that need HA.
- **Patching hosts without capacity** to evacuate them.

## Try it

You must patch all four hosts of a cluster this week, during working hours, without users noticing. Describe the procedure.

Possible answer: check the cluster can run all VMs on three hosts (N+1); check migration networking and that no VMs use local-only storage or passthrough devices (move or schedule those separately); for each host in turn: enter maintenance mode (live-migrate VMs off), patch and reboot, verify health, exit maintenance mode, let the cluster rebalance; schedule migrations of memory-heavy databases for quieter times; monitor application latency during the process.

## Summary

- Live migration pre-copies memory in rounds and pauses the VM briefly for the final copy; fast networks and moderate write rates make it converge.
- Non-converging migrations use auto-converge throttling or post-copy.
- HA restarts VMs after host failures (minutes of downtime), relying on monitoring, quorum and fencing; maintenance mode plus N+1 capacity enables patching without downtime.

## Key terms

- **Live migration:** Moving a running VM to another host with minimal pause.
- **Pre-copy:** Copying memory iteratively before the final switch.
- **Dirty page:** Memory modified since it was last copied.
- **Fencing:** Isolating or powering off a failed node before recovery.
- **Maintenance mode:** Evacuating a host so it can be serviced.
