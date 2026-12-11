---
title: Detect it with Suricata
kind: homework
submit: text
points: 20
minutes: 120
---

## Task

1. Install Suricata on a lab VM, set `HOME_NET` for your lab network, run `suricata-update`, test the configuration and start it.
2. Trigger the test alert with `curl http://testmynids.org/uid/index.html` and show it in `fast.log` and in `eve.json` (use `jq` to print only the timestamp, addresses and signature).
3. Write **three** local rules (sids 1000001 and up):
   - a DNS query for a domain name of your choice ending in `.example`,
   - an HTTP request with a User-Agent containing `sqlmap`,
   - more than 20 SSH connection attempts (SYN) from one source within 60 seconds.
4. Trigger each rule from another lab machine and show the alerts. If one doesn't fire, explain what you fixed.
5. Explain one way each rule could produce false positives, and how you would tune it.
6. Optional: run Suricata on the capture from "Investigate a packet capture" with `suricata -r` and list the alerts.

## What to hand in

Your `HOME_NET` setting, your three rules, the commands used to trigger them, the alert output, and your tuning explanations.

## How it's graded

| Criterion | Points |
| --- | --- |
| Suricata installed, configured and the test alert shown in both logs | 5 |
| Three correct rules with unique sids | 6 |
| Each rule triggered and shown firing | 5 |
| Sensible false-positive and tuning analysis | 4 |
