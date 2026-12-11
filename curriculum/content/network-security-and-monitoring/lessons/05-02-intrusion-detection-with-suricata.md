---
title: Intrusion detection with Suricata
module: 5
position: 2
minutes: 30
objectives:
  - Explain IDS and IPS, and signature and anomaly detection
  - Install Suricata, update rules and read alerts in fast.log and eve.json
  - Write and test a simple local rule
  - Tune rules to reduce false positives
skills: [intrusion-detection]
sources:
  - title: "Suricata documentation: Quickstart guide"
    url: https://docs.suricata.io/en/latest/quickstart.html
  - title: "Suricata documentation: Rules format"
    url: https://docs.suricata.io/en/latest/rules/intro.html
  - title: "Suricata documentation: EVE JSON output"
    url: https://docs.suricata.io/en/latest/output/eve/eve-json-output.html
---

## Why this matters

Firewalls decide by addresses and ports; they can't tell an exploit from a normal request on port 443. An **intrusion detection system (IDS)** inspects traffic for signs of attacks: exploit patterns, malware communication, scans, policy violations. Suricata is a free, widely used open-source IDS (also used inside many commercial products and platforms such as Security Onion).

## Concepts

- **IDS** watches a copy of the traffic (from a SPAN port, tap or the host's interface) and raises **alerts**.
- **IPS** (intrusion prevention) sits **inline** and can drop malicious traffic. More protective, but a false positive now blocks real users, so most teams start in IDS mode.
- **Signature-based** detection matches known patterns (rules). Precise for known threats, blind to new ones.
- **Anomaly-based** detection flags deviations from normal (lesson 4.3). Catches new things, with more false positives.

## Installing and running

On Ubuntu, Suricata is in the package repositories (the project also offers a PPA with newer versions):

```bash
sudo apt install suricata
sudo suricata-update                 # download the free ET Open ruleset
```

In `/etc/suricata/suricata.yaml`, set `HOME_NET` to your networks (for example `"[10.10.0.0/16]"`) and the capture interface under `af-packet`. Test the configuration and start the service:

```bash
sudo suricata -T -c /etc/suricata/suricata.yaml -v   # test configuration
sudo systemctl restart suricata
```

Check that it detects something. The Suricata quickstart uses this harmless test URL, which returns text that a rule recognises:

```bash
curl http://testmynids.org/uid/index.html
sudo tail /var/log/suricata/fast.log
```

You should see an alert containing `GPL ATTACK_RESPONSE id check returned root`.

You can also analyse a saved capture offline, which is ideal for practice:

```bash
suricata -r capture.pcap -l ./out    # writes fast.log and eve.json into ./out
```

## Reading alerts

`fast.log` gives one line per alert. **`eve.json`** gives one JSON object per event (alerts, plus DNS, HTTP, TLS and flow records), with fields such as `timestamp`, `src_ip`, `dest_ip`, `dest_port`, `proto`, `alert.signature`, `alert.signature_id` and `alert.severity`. SIEMs ingest `eve.json`. With `jq`:

```bash
jq -c 'select(.event_type=="alert") | [.timestamp, .src_ip, .dest_ip, .alert.signature]' /var/log/suricata/eve.json
```

## Writing a rule

A rule has an **action**, a **header** and **options**:

```text
alert dns $HOME_NET any -> any any (msg:"LOCAL DNS query to known bad domain"; dns.query; content:"bad-domain.example"; nocase; endswith; sid:1000001; rev:1;)
```

- `alert dns $HOME_NET any -> any any`: DNS traffic from our networks to anywhere.
- `dns.query; content:"bad-domain.example"; nocase; endswith;`: the queried name ends with that text, ignoring case. `dns.query` is a **sticky buffer**: the following `content` matches inside the query name only.
- `msg` is the alert text; `sid` is a unique ID (use 1000000–1999999 for your own rules); `rev` is the rule version.

A threshold rule for many SSH connection attempts from one source:

```text
alert tcp $EXTERNAL_NET any -> $HOME_NET 22 (msg:"LOCAL many SSH connection attempts"; flow:to_server; flags:S; threshold:type both, track by_src, count 20, seconds 60; sid:1000002; rev:1;)
```

`flags:S` matches the initial SYN; the threshold alerts at most once per source per minute when 20 attempts are seen.

Put local rules in a file such as `/var/lib/suricata/rules/local.rules`, add it under `rule-files:` in `suricata.yaml`, test with `suricata -T`, and restart. Then **trigger the rule on purpose** (for example `dig bad-domain.example` from a lab machine) and confirm the alert appears.

## Tuning

A new IDS produces many alerts. Most work is **tuning**:

- Set `HOME_NET` correctly: many rules depend on it.
- Disable rules for software you don't have (with `suricata-update`'s `disable.conf`), rather than ignoring their alerts.
- Use **suppression** for known-good sources (for example your vulnerability scanner) instead of deleting useful rules.
- Track false positives and adjust; an IDS nobody trusts is an IDS nobody reads.

Remember the limits: encrypted traffic hides payloads, so rules increasingly match metadata (TLS server names, certificate details, JA3/JA4 fingerprints, DNS).

## Common mistakes

- **Wrong `HOME_NET`**, so directional rules never fire or always fire.
- **Running as IPS on day one** and blocking legitimate traffic.
- **Never testing** that detection works.
- **Duplicate `sid` numbers** in local rules.

## Try it

Write a rule that alerts when any host in `HOME_NET` sends an HTTP request whose User-Agent contains `sqlmap` (an attack tool).

Possible answer:

```text
alert http $HOME_NET any -> any any (msg:"LOCAL sqlmap user agent"; flow:established,to_server; http.user_agent; content:"sqlmap"; nocase; sid:1000003; rev:1;)
```

Test it in the lab with `curl -A "sqlmap/1.8" http://LAB_SERVER/` (plain HTTP, so Suricata can see the header).

## Summary

- IDS alerts on suspicious traffic; IPS blocks inline; signature and anomaly detection complement each other.
- `suricata-update` fetches rules; `fast.log` and `eve.json` hold alerts; `-r` analyses pcaps.
- Rules: action, header, options with `msg`, buffers and `content`, unique `sid` and `rev`.
- Test detection, then tune: correct `HOME_NET`, disable irrelevant rules, suppress known-good sources.

## Key terms

- **IDS / IPS:** Intrusion detection / prevention system.
- **Signature (rule):** A pattern describing malicious or interesting traffic.
- **False positive:** An alert on harmless activity.
- **Sticky buffer:** A rule keyword that sets which part of the traffic later `content` matches apply to.
- **ET Open:** A free Suricata ruleset maintained by Proofpoint's Emerging Threats.
