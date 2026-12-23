---
title: Time synchronisation
module: 2
position: 3
minutes: 30
objectives:
  - Explain why time matters for services
  - Configure NTP with chrony
  - Troubleshoot clock problems
skills: [core-network-services, network-troubleshooting]
sources:
  - title: "RFC 5905: Network Time Protocol Version 4"
    url: https://www.rfc-editor.org/rfc/rfc5905
  - title: "chrony documentation"
    url: https://chrony-project.org/documentation.html
  - title: "Microsoft Learn: How the Windows Time service works"
    url: https://learn.microsoft.com/en-us/windows-server/networking/windows-time-service/how-the-windows-time-service-works
---

## Why this matters

Clocks drift: a typical computer clock gains or loses a few seconds a day. Left alone, servers disagree about the time by minutes within weeks, and things break in confusing ways: Kerberos refuses sign-ins (more than 5 minutes of skew), TLS certificates appear "not yet valid", TOTP codes for MFA are rejected, logs from different systems can't be correlated during an incident, scheduled jobs run at the wrong time, and distributed databases misorder writes. **NTP** keeps every clock within milliseconds of real time.

## How NTP works

NTP servers are arranged in **strata**: stratum 0 are reference clocks (GPS/GLONASS receivers, atomic clocks), stratum 1 servers connect to them directly, stratum 2 sync from stratum 1, and so on. A client exchanges four timestamps with a server and computes the **offset** (how wrong its clock is) and the **round-trip delay**:

- t1: client sends the request (client clock)
- t2: server receives it (server clock)
- t3: server sends the reply (server clock)
- t4: client receives the reply (client clock)

offset = ((t2 − t1) + (t3 − t4)) / 2, delay = (t4 − t1) − (t3 − t2)

```python
def ntp(t1, t2, t3, t4):
    return ((t2 - t1) + (t3 - t4)) / 2, (t4 - t1) - (t3 - t2)

# client clock is 2.500 s behind the server; network takes 15 ms each way; server spends 1 ms
true_ahead = 2.500
t1 = 1000.000                                   # client clock
t2 = t1 + true_ahead + 0.015                    # server clock when request arrives
t3 = t2 + 0.001
t4 = (t3 - true_ahead) + 0.015                  # client clock when reply arrives
offset, delay = ntp(t1, t2, t3, t4)
print(f"symmetric path:  offset {offset * 1000:8.1f} ms  delay {delay * 1000:5.1f} ms")

# same, but the return path takes 60 ms (asymmetric routing): the offset estimate is now off by half the asymmetry
t4b = (t3 - true_ahead) + 0.060
offset_b, delay_b = ntp(t1, t2, t3, t4b)
print(f"asymmetric path: offset {offset_b * 1000:8.1f} ms  delay {delay_b * 1000:5.1f} ms  (error {abs(offset_b - true_ahead) * 1000:.1f} ms)")
```

```text
symmetric path:  offset   2500.0 ms  delay  30.0 ms
asymmetric path: offset   2477.5 ms  delay  75.0 ms  (error 22.5 ms)
```

The method assumes the path takes equal time in both directions; asymmetry causes an error of half the difference, which is why nearby servers with low delay give the best accuracy, and why clients use several servers and pick the best. Instead of jumping the clock, NTP clients normally **slew** it (run it slightly faster or slower) so time never goes backwards; large errors at boot are corrected with a **step**.

## Designing time for an organisation

- Two to four **internal NTP servers** syncing from reliable upstreams (national time services such as VNIIFTRI in Russia, regional pools like `ru.pool.ntp.org`, cloud providers' time services, or a GPS/GLONASS appliance for isolated networks).
- All servers, network devices and clients sync from the internal servers (handed out via DHCP option 42 or configuration).
- In Active Directory, domain members sync from domain controllers, DCs from the **PDC emulator**, and the PDC emulator from a reliable external source.
- Virtual machines: use one time source (either host integration or NTP, not both fighting).
- Allow UDP 123 through firewalls between clients and the internal servers; consider **NTS** (Network Time Security) where supported to protect against spoofing.

A chrony client configuration:

```text
# /etc/chrony/chrony.conf
server ntp1.corp.example.ru iburst
server ntp2.corp.example.ru iburst
makestep 1.0 3          # step the clock if off by more than 1 s during the first 3 updates
rtcsync                 # keep the hardware clock in sync
driftfile /var/lib/chrony/drift
```

## Troubleshooting

```bash
timedatectl                 # is NTP active and the clock synchronised? which time zone?
chronyc tracking            # current offset, stratum, reference server
chronyc sources -v          # servers, reachability, offset and jitter for each
w32tm /query /status        # Windows: source, stratum, last sync
w32tm /stripchart /computer:ntp1.corp.example.ru /samples:5   # measure offset against a server
```

Common causes: UDP 123 blocked, servers unreachable by name (DNS), VMs restored from snapshots with old time, two sync mechanisms fighting, a wrong **time zone** (the clock is right in UTC but displayed wrongly; a different problem from wrong time), and a broken upstream making a whole site drift together.

## Common mistakes

- **Every device syncing directly from the internet** with no internal hierarchy.
- **Confusing time zone with time.**
- **Hypervisor sync and NTP both active** on VMs.
- **Ignoring time in monitoring** until Kerberos breaks.
- **Only one time server.**

## Try it

On Monday, users in one branch can't sign in to domain services ("the time difference between the client and server is too great"), while other branches are fine. What do you check?

Possible answer: Kerberos skew over 5 minutes in that branch: check a client's and the branch DC's time against a reference (`w32tm /stripchart`), find what that branch syncs from (a local DC or appliance that lost its upstream, a firewall change blocking UDP 123 at the weekend, a VM host with a wrong clock), fix the source, resync (`w32tm /resync`), and add monitoring of time offset for DCs and NTP servers.

## Summary

- Correct time underpins Kerberos, TLS, MFA codes, logs and distributed systems.
- NTP computes offset and delay from four timestamps through a stratum hierarchy; asymmetric paths cause errors, so use nearby, multiple servers; clients slew rather than jump.
- Build an internal hierarchy (AD: PDC emulator at the top), configure chrony or w32time, and troubleshoot with timedatectl, chronyc and w32tm.

## Key terms

- **NTP:** Network Time Protocol.
- **Stratum:** Distance from a reference clock.
- **Offset:** How far a clock is from the server's time.
- **Slew / step:** Gradual adjustment / immediate jump of the clock.
- **PDC emulator:** The AD domain controller that is the domain's time source.
- **NTS:** Network Time Security for authenticated NTP.
