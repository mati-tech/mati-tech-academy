---
title: Passive reconnaissance
module: 2
position: 1
minutes: 35
objectives:
  - Gather information without touching targets
  - Use DNS and certificate transparency
  - Respect privacy limits
skills: [pentest-discovery-exploitation]
sources:
  - title: "Certificate Transparency: how CT works"
    url: https://certificate.transparency.dev/howctworks/
  - title: "OWASP WSTG: Information gathering"
    url: https://owasp.org/www-project-web-security-testing-guide/latest/4-Web_Application_Security_Testing/01-Information_Gathering/
  - title: "MITRE ATT&CK: Reconnaissance tactic"
    url: https://attack.mitre.org/tactics/TA0043/
---

## Why this matters

Real attackers spend most of their time learning about a target before sending a single packet: which domains and subdomains it has, which cloud services it uses, who works there, what technologies appear in job adverts, which passwords leaked in old breaches. **Passive reconnaissance** uses public sources without interacting with the target's systems. For defenders and testers it reveals the organisation's **real attack surface**, which is usually larger than its asset inventory: forgotten test sites, old marketing domains, exposed code repositories.

## Sources

| Source | What it reveals |
|---|---|
| **DNS** (records, zone history, passive DNS services) | Hosts, mail providers (MX), SaaS verification records (TXT), cloud services |
| **Certificate Transparency logs** (crt.sh, Censys) | Every publicly trusted TLS certificate issued, so subdomains like `vpn.`, `staging.`, `jira.` |
| **Search engines and archives** | Exposed documents, login pages, old pages (Wayback Machine) |
| **Internet scan databases** (Shodan, Censys) | Services and versions already seen on the target's IPs |
| **Code hosting** (GitHub, GitLab) | Leaked keys, internal hostnames, configuration |
| **WHOIS / RIR data** | IP ranges assigned to the organisation |
| **People** (company site, LinkedIn, job ads) | Names, email format, technologies in use |

Within an engagement, stay inside the agreed scope even for passive work, and handle personal information carefully: you are profiling an **organisation**, not building dossiers on individuals.

## Finding subdomains in certificate data

Certificate Transparency makes every public certificate visible, which is great for finding forgotten hosts. The example processes a saved export of CT results (the JSON shape crt.sh returns) for a client domain and groups what it finds:

```python
import json, re
from collections import defaultdict
ct_export = json.loads("""[
 {"name_value": "www.example-client.com\\nexample-client.com", "not_before": "2026-10-01", "issuer_name": "C=US, O=Let's Encrypt, CN=R11"},
 {"name_value": "vpn.example-client.com", "not_before": "2026-08-14", "issuer_name": "C=US, O=DigiCert Inc"},
 {"name_value": "staging-api.example-client.com", "not_before": "2025-03-02", "issuer_name": "C=US, O=Let's Encrypt, CN=R3"},
 {"name_value": "jenkins.dev.example-client.com", "not_before": "2024-11-20", "issuer_name": "C=US, O=Let's Encrypt, CN=R3"},
 {"name_value": "*.shop.example-client.com", "not_before": "2026-09-09", "issuer_name": "C=US, O=Amazon"},
 {"name_value": "mail.example-client.com", "not_before": "2026-07-30", "issuer_name": "C=US, O=DigiCert Inc"},
 {"name_value": "old-crm.example-client.com", "not_before": "2021-05-17", "issuer_name": "C=US, O=Let's Encrypt, CN=R3"}
]""")
INTERESTING = re.compile(r"(dev|staging|test|jenkins|jira|git|vpn|admin|old|crm|backup)")
names = defaultdict(list)
for cert in ct_export:
    for n in cert["name_value"].split("\n"): names[n.lower()].append(cert["not_before"])
print(f"{len(names)} unique names from {len(ct_export)} certificates")
for n in sorted(names):
    last = max(names[n]); tag = []
    if n.startswith("*."): tag.append("wildcard: more hosts under it")
    if INTERESTING.search(n): tag.append("interesting: " + INTERESTING.search(n).group(1))
    if last < "2025-01-01": tag.append("no certificate since " + last[:4] + ": forgotten?")
    print(f"  {n:36} last cert {last}  {'; '.join(tag)}")
```

```text
8 unique names from 7 certificates
  *.shop.example-client.com            last cert 2026-09-09  wildcard: more hosts under it
  example-client.com                   last cert 2026-10-01  
  jenkins.dev.example-client.com       last cert 2024-11-20  interesting: jenkins; no certificate since 2024: forgotten?
  mail.example-client.com              last cert 2026-07-30  
  old-crm.example-client.com           last cert 2021-05-17  interesting: old; no certificate since 2021: forgotten?
  staging-api.example-client.com       last cert 2025-03-02  interesting: staging
  vpn.example-client.com               last cert 2026-08-14  interesting: vpn
  www.example-client.com               last cert 2026-10-01
```

From public data alone: a CI server (`jenkins.dev`), a staging API, a VPN, an old CRM whose certificate stopped renewing years ago (a decommissioned system, or one nobody patches), and a wildcard pointing to more shop hosts, probably on Amazon. Each becomes a question for the client ("is old-crm yours and still running?") and, if in scope, a candidate for active testing.

## From recon to plan

Record each finding with its source and date, confirm ownership with the client, and decide which assets to test actively. Typical recon outputs: an asset list (domains, IPs, cloud services), technology fingerprints, email address format, exposed credentials or secrets (report immediately), and a list of high-value targets.

## Common mistakes

- **Skipping recon** and missing forgotten assets.
- **Testing discovered hosts** without confirming ownership and scope.
- **Treating old data as current** (check dates).
- **Collecting personal data** beyond what the test needs.
- **Not reporting leaked secrets** found in public repositories immediately.

## Try it

Your recon finds a public GitHub repository by a client developer containing `config.prod.yml` with a database password. What do you do?

Possible answer: stop and report it immediately to the client's emergency contact as a critical finding (it's a live exposure, not a test result). Don't use the password unless the rules of engagement explicitly allow it; record where and when you found it (screenshot, commit hash) without copying the secret into your notes. Recommend rotating the credential, removing it from the repository history, enabling secret scanning, and checking database logs for misuse.

## Summary

- Passive recon gathers information from public sources without touching the target: DNS, CT logs, archives, scan databases, code hosting, WHOIS and public staff information.
- It reveals the real attack surface, including forgotten and shadow assets.
- Confirm ownership and scope before active testing, minimise personal data and report exposed secrets at once.

## Key terms

- **Passive reconnaissance:** Information gathering without interacting with target systems.
- **Certificate Transparency:** Public logs of issued TLS certificates.
- **Attack surface:** Everything an attacker could try to reach.
- **Shadow IT:** Systems run without the IT department's knowledge.
- **OSINT:** Open-source intelligence from public information.
