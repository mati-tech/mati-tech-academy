---
title: Cloud incident response
module: 5
position: 2
minutes: 35
objectives:
  - Prepare accounts, access and tooling for cloud incident response
  - Contain compromised identities, instances and storage safely
  - Collect evidence and investigate using cloud logs and snapshots
  - Eradicate, recover and learn from cloud incidents
skills: [cloud-threat-detection]
sources:
  - title: "AWS Security Incident Response Guide"
    url: https://docs.aws.amazon.com/whitepapers/latest/aws-security-incident-response-guide/aws-security-incident-response-guide.html
  - title: "NIST SP 800-61 Rev. 3: Incident Response Recommendations"
    url: https://csrc.nist.gov/pubs/sp/800/61/r3/final
  - title: "Microsoft: Incident response playbooks"
    url: https://learn.microsoft.com/en-us/security/operations/incident-response-playbooks
---

## Why this matters

When an alert says an access key is being used from an unknown country to create users and download data, the next hour decides whether this is a minor event or a headline breach. Cloud incidents move fast because attackers use the same APIs as you. Teams that have prepared access, tools and playbooks contain them in minutes; others lose hours finding who has admin rights.

## Preparation

- **Incident response access:** dedicated IR roles in every account (read-only for investigation, a limited "containment" role), usable even if the normal identity provider is compromised (break-glass), tested regularly.
- **Logs ready:** organisation trails, flow logs, data events for sensitive resources, central archive (lesson 5.1).
- **A forensics account** to receive snapshots and analyse them in isolation.
- **Playbooks** for the common scenarios: leaked access key, compromised instance or container, compromised user/console session, public data exposure, ransomware/deletion, crypto-mining.
- **Contacts:** cloud provider support (and its security team), legal, privacy/data protection officer, communications.
- **Exercises:** tabletop and simulated incidents (for example with Stratus Red Team or CloudGoat in a lab).

## The response cycle

Following NIST: **detect and analyse → contain → eradicate → recover → learn**, with evidence preserved throughout.

### Contain

Act fast, but preserve evidence and avoid tipping off a careful attacker if it would cost you visibility.

| Compromised | Containment actions |
| --- | --- |
| **Access key** | Deactivate the key (don't delete yet: keep for investigation); check for other keys and new identities created |
| **Role sessions** (stolen temporary credentials) | Revoke active sessions: attach a deny policy with `aws:TokenIssueTime` before now ("Revoke active sessions" in the console) |
| **Console user / federated identity** | Disable the user in the identity provider, revoke sessions and refresh tokens, reset MFA |
| **Instance** | Snapshot disks; capture memory if feasible; move to an isolation security group (no inbound/outbound); detach from autoscaling/load balancer; keep it running or stopped per playbook |
| **Container / pod** | Isolate with a NetworkPolicy, cordon the node, capture image and logs, scale down the workload |
| **Public storage** | Turn on block public access; review access logs for downloads |

```bash
# deactivate a leaked key
aws iam update-access-key --user-name ci-deploy --access-key-id AKIAEXAMPLE123 --status Inactive

# isolate an instance and snapshot its volume for forensics
aws ec2 modify-instance-attribute --instance-id i-0abc --groups sg-0isolation
aws ec2 create-snapshot --volume-id vol-0def --description "IR-2026-031 i-0abc root volume"
```

### Investigate

- Build a **timeline** from CloudTrail (or equivalents) for the compromised identity: first malicious activity, what was created, read, changed or deleted; source IPs and user agents.
- Search for **persistence**: new users, keys, roles, trust policy changes, Lambda functions, scheduled tasks, instance profiles, federation changes.
- Check **data access**: S3 data events, database logs, snapshot sharing.
- Check **other accounts** reachable via role trusts.
- Analyse instance snapshots in the forensics account (mount read-only).
- Tools: CloudTrail Lake / Athena queries, Microsoft Sentinel, Google SecOps, open-source tools for timeline analysis.

### Eradicate and recover

- Remove attacker resources and persistence; rotate all credentials the attacker could have seen (keys, secrets, database passwords).
- Rebuild compromised instances from clean images rather than cleaning them.
- Restore data from immutable backups if it was modified or deleted.
- Fix the root cause (the leaked key's source, the vulnerability, the misconfiguration) and add detections for the techniques used.

### Notify and learn

- Legal and regulatory notifications for personal data breaches (deadlines such as GDPR's 72 hours to the authority; local laws vary), customers and partners as required.
- Blameless postmortem with action items: guardrails, least privilege, detection gaps.

## Common mistakes

- **Deleting the compromised key or instance immediately**, destroying evidence.
- **Only rotating the obviously leaked key** and missing attacker persistence.
- **No IR access** prepared, so responders wait for permissions.
- **Cleaning a compromised host** instead of rebuilding it.

## Try it

1. An access key belonging to a CI user was leaked 6 hours ago. Write the first eight steps of your response.
2. Why snapshot an instance before terminating it?

Possible answers: 1. Declare an incident and assign roles; deactivate the key; query CloudTrail for all activity by the key in the last days; identify created or changed resources (users, keys, roles, instances, functions) and data accessed; revoke sessions of any roles it assumed; deactivate attacker-created keys and remove persistence; stop/isolate attacker resources (snapshot first if they hold evidence); rotate secrets the CI user could read and replace the key with OIDC; then notify stakeholders as required and schedule the postmortem. 2. The disk (and ideally memory) holds evidence: malware, attacker tools, logs, how they got in and what they did. Terminating destroys it; a snapshot preserves it for forensic analysis in an isolated account.

## Summary

- Prepare IR roles, logs, a forensics account, playbooks, contacts and exercises before incidents.
- Contain quickly per resource type while preserving evidence (deactivate keys, revoke sessions, isolate and snapshot).
- Investigate with timelines from audit logs, hunt for persistence and data access, check connected accounts.
- Eradicate, rebuild, rotate, restore from immutable backups, fix root causes, notify as required and learn.

## Key terms

- **Containment:** Limiting an incident's spread and impact.
- **Session revocation:** Invalidating temporary credentials already issued.
- **Forensics account:** An isolated account for analysing evidence.
- **Persistence:** Mechanisms attackers create to keep access.
- **Playbook:** A predefined response procedure for a type of incident.
