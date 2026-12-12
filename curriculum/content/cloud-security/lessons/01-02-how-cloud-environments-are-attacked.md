---
title: How cloud environments are attacked
module: 1
position: 2
minutes: 30
objectives:
  - Describe the most common cloud attack paths
  - Explain how attackers escalate privileges and move laterally in the cloud
  - Learn defensive lessons from real cloud incidents
skills: [cloud-threat-detection]
sources:
  - title: "MITRE ATT&CK: Cloud matrix"
    url: https://attack.mitre.org/matrices/enterprise/cloud/
  - title: "Cloud Security Alliance: Top Threats to Cloud Computing"
    url: https://cloudsecurityalliance.org/research/topics/top-threats
  - title: "CISA: Cloud security technical reference architecture"
    url: https://www.cisa.gov/resources-tools/resources/cloud-security-technical-reference-architecture
---

## Why this matters

To defend a cloud environment you need to think like the people attacking it. Cloud attacks rarely involve exotic exploits; they chain simple weaknesses: a leaked key, a role that can do too much, a forgotten public endpoint. Recognising these paths tells you where controls matter most.

## Initial access

- **Leaked credentials:** access keys committed to GitHub, baked into mobile apps or container images, pasted in chat or tickets. Bots scan public repositories and find keys within minutes.
- **Phishing and token theft:** stealing console sessions or OAuth tokens (including MFA prompt bombing and adversary-in-the-middle phishing).
- **Exposed services:** public storage buckets, databases or Elasticsearch/Kibana open to the internet, Kubernetes dashboards, admin panels without authentication.
- **Vulnerable applications:** web vulnerabilities such as SSRF or remote code execution, giving access to the workload's identity.
- **Supply chain:** compromised dependencies, CI/CD systems or third-party SaaS integrations holding cloud tokens.

## Inside the account

1. **Steal workload credentials.** Code running on a VM or container can request the instance's role credentials from the **metadata service** (169.254.169.254). An SSRF bug can make the application fetch them for the attacker. IMDSv2 (token-required) on AWS and equivalent protections reduce this.
2. **Enumerate:** list buckets, roles, functions and secrets with the stolen identity.
3. **Escalate privileges:** use IAM permissions that grant more permissions: `iam:PassRole` plus the ability to create a function or VM with a powerful role, `iam:CreatePolicyVersion`, attaching admin policies to yourself, updating a function's code that runs with a privileged role.
4. **Move laterally:** assume roles in other accounts through trust relationships, read secrets with database passwords, pivot to on-premises via VPN.
5. **Act on objectives:** copy data (exfiltrate snapshots by sharing them with the attacker's account), deploy crypto-miners on expensive GPU instances, ransomware (deleting backups, encrypting with attacker keys), or persistence (new users, access keys, roles with external trust).
6. **Evade defences:** disable CloudTrail or GuardDuty, delete logs, operate in unused regions.

## Real incidents

- **Capital One (2019):** an SSRF vulnerability in a misconfigured web application firewall let the attacker retrieve the instance role's credentials from the metadata service; the role could list and read many S3 buckets, exposing data of about 100 million people. Lessons: least privilege for workload roles, IMDSv2, detection of unusual S3 access.
- **Exposed buckets and databases:** many organisations have leaked millions of records through storage left public or databases with no password. Lessons: block public access at the account level, posture scanning.
- **Leaked keys to crypto-mining:** keys pushed to public repositories used within minutes to launch GPU instances in every region, causing huge bills. Lessons: no long-lived keys, secret scanning, budgets and alerts, region guardrails.
- **CI/CD compromise (Codecov, 2021):** a modified script exfiltrated environment variables, including cloud credentials, from customers' CI pipelines. Lessons: short-lived OIDC credentials, least privilege in pipelines, pinned dependencies.
- **Snowflake customer breaches (2024):** attackers used credentials stolen by infostealer malware to log in to customers' Snowflake accounts that didn't enforce MFA, then exported data. Lessons: MFA everywhere, network policies, monitoring logins.

## Mapping to defences

| Attack step | Key defences |
| --- | --- |
| Leaked keys | No long-lived keys; OIDC/workload identity; secret scanning; key rotation |
| Phishing, token theft | Phishing-resistant MFA; conditional access; short sessions |
| Exposed services | Block public access; private endpoints; posture scanning |
| Metadata credential theft | IMDSv2; least-privilege workload roles; WAF rules for SSRF |
| Privilege escalation | Least privilege; no wildcard IAM; permission boundaries; IAM analysis tools |
| Exfiltration, ransomware | Encryption with controlled keys; immutable backups in separate accounts; detection |
| Defence evasion | Guardrails denying log/security service changes; central log archive |

## Common mistakes

- **Assuming attackers need sophisticated exploits.**
- **Workload roles with broad permissions** "for convenience".
- **No budget alerts**, so crypto-mining is discovered from the bill.
- **Logs that attackers can delete.**

## Try it

1. An attacker finds an SSRF vulnerability in your app running on a VM. Describe what they might do next and three controls that would limit damage.
2. Why do attackers often launch resources in regions you don't use?

Possible answers: 1. Request the metadata service through the SSRF to get the instance role's temporary credentials, then use them to list and download data the role can reach or escalate privileges. Controls: IMDSv2 (requires a session token the SSRF can't easily obtain), least-privilege instance role, WAF/input validation against SSRF, and detection of the role's credentials being used from outside the instance (GuardDuty finding). 2. Activity there is less likely to be noticed because teams don't monitor those regions; guardrails denying unused regions and organisation-wide detection prevent this.

## Summary

- Initial access: leaked credentials, phishing, exposed services, vulnerable apps, supply chain.
- Inside: steal workload credentials, enumerate, escalate through IAM, move laterally, exfiltrate or abuse resources, evade detection.
- Real breaches show simple, preventable weaknesses; map each step to concrete controls.

## Key terms

- **SSRF:** Server-side request forgery, making a server send requests the attacker chooses.
- **Instance metadata service:** An endpoint giving instances information and role credentials.
- **Privilege escalation:** Gaining more permissions than initially obtained.
- **Lateral movement:** Moving from one compromised resource or account to others.
- **Exfiltration:** Unauthorised copying of data out of an environment.
- **MITRE ATT&CK:** A knowledge base of attacker techniques.
