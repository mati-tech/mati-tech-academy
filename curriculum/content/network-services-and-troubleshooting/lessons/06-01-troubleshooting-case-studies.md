---
title: Troubleshooting case studies
module: 6
position: 1
minutes: 40
objectives:
  - Work through realistic multi-layer incidents
  - Form and test hypotheses
  - Write clear incident notes
skills: [network-troubleshooting]
sources:
  - title: "Google SRE book: Effective troubleshooting"
    url: https://sre.google/sre-book/effective-troubleshooting/
  - title: "PagerDuty: Incident response documentation"
    url: https://response.pagerduty.com/
  - title: "Atlassian: Incident postmortems"
    url: https://www.atlassian.com/incident-management/postmortem
---

## Why this matters

Real incidents rarely match one lesson. They mix layers, come with misleading reports, and happen under time pressure with people asking for updates. Working through cases builds the habit that matters most: collect facts, form a hypothesis, test it with one command, and move on. Each case below gives the report, the investigation and the lesson. Try to predict the cause before reading the resolution.

## Case 1: "Email is down" on Monday morning

**Report**: several users can't send email from Outlook; webmail works.

**Investigation**: scope shows only users who connected through the VPN since Saturday. Outlook reports authentication errors. On an affected laptop, `w32tm /query /status` shows the clock is 7 minutes off. The VPN gateway was replaced on Saturday, and the new gateway's DHCP for VPN clients hands out an NTP server that doesn't exist; laptops that slept over the weekend drifted. Kerberos against the mail server fails beyond 5 minutes of skew; webmail uses a different authentication path.

**Fix and lesson**: correct the VPN client NTP option, resync clocks. Lesson: time is a dependency (lesson 2.3), and "what changed?" (the gateway) beats random checks.

## Case 2: The website works for everyone except one branch

**Report**: Kazan office users get "This site can't be reached" for `portal.example.ru`; Moscow is fine.

**Investigation**: from Kazan, `dig portal.example.ru` returns 10.20.0.15 (the old internal address), while Moscow returns the new address. The Kazan site has its own DNS server with a **secondary zone**; its zone transfer from the primary failed three weeks ago after a firewall change, and the old record outlived the migration. `dig @kazan-dns example.ru SOA` shows an old serial.

**Fix and lesson**: allow TCP 53 between DNS servers, force a zone transfer, add monitoring comparing SOA serials. Lesson: compare working and failing cases, and monitor replication, not just availability.

## Case 3: Video calls choppy every afternoon

**Report**: calls break up from about 14:00 to 17:00 in the main office.

**Investigation**: `mtr` to the call provider shows jitter rising from 5 ms to 80 ms in the afternoon with 1–2% loss at the first hop (the office firewall's internet link). Interface graphs show the 300 Mbit/s link at 100% during that time; NetFlow reveals large cloud backup uploads scheduled for 14:00.

**Fix and lesson**: move backups to the night, add QoS prioritising voice/video and shaping bulk traffic, consider more capacity. Lesson: performance problems at fixed times point to scheduled jobs or usage peaks; utilisation graphs and flow data find them quickly.

## Case 4: Intermittent 502 errors after a "routine" change

**Report**: 10–20% of requests to the CRM fail with 502 since the evening change window.

**Investigation**: the proxy error log shows "upstream prematurely closed connection" for back end 10.20.10.12 only. That server's application was upgraded and its keep-alive timeout is now 5 seconds, shorter than nginx's idle upstream connections (keepalive 32). nginx sometimes reuses a connection just as the app closes it.

**Fix and lesson**: make the app's keep-alive timeout longer than the proxy's (or reduce the proxy's `keepalive_timeout` for upstreams), and roll changes through one back end at a time with monitoring. Lesson: intermittent failures often involve timeouts between two components; per-backend logs (lesson 5.2) localise them.

## Case 5: New VLAN, no network

**Report**: devices in the new lab VLAN get APIPA addresses.

**Investigation**: a capture on the DHCP server shows no Discover from that VLAN. The router has the VLAN interface but no `ip helper-address`.

**Fix and lesson**: add the relay. Lesson: a checklist for new VLANs (gateway, relay, scope, firewall rules, documentation) prevents this every time (lesson 2.1).

## Writing incident notes

During an incident, keep a running log with timestamps: what you observed, what you tested and the result, what you changed. Afterwards, write a short **blameless postmortem**:

- Summary and impact (who, what, how long).
- Timeline (detection, key findings, mitigation, resolution).
- Root cause and contributing factors.
- What went well, what didn't.
- Action items with owners and dates (monitoring, automation, checklists, design fixes).

Status updates during the incident follow a simple pattern: what's affected, what we know, what we're doing, next update time.

## Common mistakes

- **Changing several things at once** under pressure.
- **Not recording** what was tried, so others repeat it.
- **Stopping at mitigation** without finding the cause.
- **Blaming individuals** instead of fixing systems and processes.
- **Ignoring "what changed?"**, usually the fastest question.

## Try it

Users across the company report that "everything is slow" since 09:30. Write your first five actions and the first status update.

Possible answer: (1) check monitoring dashboards for what changed at 09:30 (latency, errors, link utilisation, DNS response times); (2) test from a user's network: DNS resolution time, connect time and time to first byte for two different services (`curl -w`); (3) check the change calendar for changes around 09:30; (4) check core infrastructure: DNS servers' load and response, internet link utilisation, firewall CPU and session counts; (5) assign roles (incident lead, communications) and start an incident log. Status: "Since 09:30 many users experience slowness across several applications. We are investigating; early checks focus on shared infrastructure (DNS, internet link, firewall). Next update at 10:15."

## Summary

- Real incidents cross layers; start with scope, "what changed?", and comparisons between working and failing cases.
- Test one hypothesis at a time with targeted commands; time, DNS replication, capacity peaks, timeouts and forgotten relays are frequent culprits.
- Keep incident logs, give regular status updates and write blameless postmortems with owned actions.

## Key terms

- **Hypothesis-driven troubleshooting:** Testing specific explanations one by one.
- **Mitigation:** Reducing impact before the root cause is fixed.
- **Root cause:** The underlying reason for an incident.
- **Blameless postmortem:** A review focused on systems, not individuals.
- **Incident log:** A timestamped record of actions and findings.
