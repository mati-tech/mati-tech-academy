---
title: Cloud logging and threat detection
module: 5
position: 1
minutes: 35
objectives:
  - Collect the cloud logs needed for detection and investigation
  - Use managed threat detection services and understand their findings
  - Write detections over audit logs for common attacker behaviours
  - Centralise logs and alerts in a SIEM
skills: [cloud-threat-detection]
sources:
  - title: "AWS CloudTrail User Guide"
    url: https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-user-guide.html
  - title: "Amazon GuardDuty finding types"
    url: https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_finding-types-active.html
  - title: "Microsoft Defender for Cloud"
    url: https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-cloud-introduction
  - title: "Sigma detection rules"
    url: https://github.com/SigmaHQ/sigma
---

## Why this matters

Prevention eventually fails: a key leaks, a phishing email works, a new vulnerability appears. What matters then is how fast you notice. In the cloud, almost every action leaves a record in audit logs, so attackers can be detected early, if the right logs are collected, protected and watched.

## The logs you need

| Log | AWS | Azure | Google Cloud | Shows |
| --- | --- | --- | --- | --- |
| **Control-plane audit** | CloudTrail management events | Activity Log, Entra audit/sign-in logs | Admin Activity audit logs | Who did what to which resource, from where |
| **Data access** | CloudTrail data events (S3, Lambda) | Storage/Key Vault diagnostic logs | Data Access audit logs | Reads and writes of data (volume can be large; enable for sensitive resources) |
| **Network** | VPC Flow Logs, DNS query logs | NSG/VNet flow logs, DNS logs | VPC Flow Logs, Cloud DNS logs | Connections and lookups |
| **Workload** | OS, container, application logs | Same | Same | What happened inside |
| **Identity provider** | Identity Center / IdP logs | Entra sign-in logs | Workspace / IdP logs | Logins, MFA, risky sign-ins |
| **Edge** | WAF, load balancer, CDN logs | Same | Same | Attacks and traffic patterns |

Best practices: enable organisation-wide trails in all regions; deliver to the central **log-archive account** with object lock; restrict access; retain at least a year (longer where required); monitor that logging is still on.

## Managed threat detection

Turn these on organisation-wide; they analyse logs with threat intelligence and machine learning:

- **Amazon GuardDuty** (CloudTrail, VPC flow, DNS, S3, EKS, runtime, malware scanning), **Microsoft Defender for Cloud** (servers, containers, storage, databases, Key Vault, Resource Manager), **Google Security Command Center** (Event Threat Detection, Container Threat Detection).
- Typical findings: instance credentials used from outside AWS, API calls from Tor or known-malicious IPs, crypto-mining DNS lookups, unusual S3 data access, disabling of logging, brute-force on exposed instances, anomalous behaviour by an identity.

## Writing your own detections

Managed services don't know your environment. Add detections for your high-risk actions. A small example over CloudTrail-style events:

```python
import json
from collections import Counter

events = [json.loads(line) for line in """
{"eventTime":"2026-03-14T02:11:05Z","eventName":"ConsoleLogin","userIdentity":{"type":"Root"},"sourceIPAddress":"203.0.113.50","additionalEventData":{"MFAUsed":"No"},"awsRegion":"us-east-1"}
{"eventTime":"2026-03-14T02:13:40Z","eventName":"StopLogging","userIdentity":{"type":"IAMUser","userName":"ci-deploy"},"sourceIPAddress":"198.51.100.7","awsRegion":"eu-central-1"}
{"eventTime":"2026-03-14T02:15:02Z","eventName":"CreateAccessKey","userIdentity":{"type":"IAMUser","userName":"ci-deploy"},"requestParameters":{"userName":"backup-admin"},"sourceIPAddress":"198.51.100.7","awsRegion":"eu-central-1"}
{"eventTime":"2026-03-14T02:16:30Z","eventName":"RunInstances","userIdentity":{"type":"IAMUser","userName":"ci-deploy"},"requestParameters":{"instanceType":"p4d.24xlarge"},"sourceIPAddress":"198.51.100.7","awsRegion":"ap-southeast-1"}
{"eventTime":"2026-03-14T02:16:31Z","eventName":"RunInstances","userIdentity":{"type":"IAMUser","userName":"ci-deploy"},"requestParameters":{"instanceType":"p4d.24xlarge"},"sourceIPAddress":"198.51.100.7","awsRegion":"sa-east-1"}
{"eventTime":"2026-03-14T09:02:12Z","eventName":"GetObject","userIdentity":{"type":"AssumedRole","arn":"arn:aws:sts::111122223333:assumed-role/shop-api/i-0abc"},"sourceIPAddress":"10.10.16.21","awsRegion":"eu-central-1"}
""".strip().splitlines()]

APPROVED_REGIONS = {"eu-central-1", "eu-west-1"}
TAMPERING = {"StopLogging", "DeleteTrail", "DeleteDetector", "PutEventSelectors", "DisableSecurityHub"}
PERSISTENCE = {"CreateAccessKey", "CreateUser", "CreateLoginProfile", "AttachUserPolicy", "UpdateAssumeRolePolicy"}

def who(e):
    u = e["userIdentity"]
    return u.get("userName") or u.get("arn") or u["type"]

alerts = []
for e in events:
    name, user = e["eventName"], who(e)
    if e["userIdentity"]["type"] == "Root":
        mfa = e.get("additionalEventData", {}).get("MFAUsed")
        alerts.append(("CRITICAL", e["eventTime"], f"root activity ({name}), MFA={mfa}, from {e['sourceIPAddress']}"))
    if name in TAMPERING:
        alerts.append(("CRITICAL", e["eventTime"], f"logging/security tampering: {name} by {user}"))
    if name in PERSISTENCE:
        alerts.append(("HIGH", e["eventTime"], f"possible persistence: {name} by {user} -> {e.get('requestParameters')}"))
    if e["awsRegion"] not in APPROVED_REGIONS and name != "ConsoleLogin":
        alerts.append(("HIGH", e["eventTime"], f"activity in unapproved region {e['awsRegion']}: {name} by {user}"))

for severity, time, text in sorted(alerts, key=lambda a: a[1]):
    print(f"{severity:8s} {time}  {text}")
print("events per identity:", dict(Counter(who(e) for e in events)))
```

```text
CRITICAL 2026-03-14T02:11:05Z  root activity (ConsoleLogin), MFA=No, from 203.0.113.50
CRITICAL 2026-03-14T02:13:40Z  logging/security tampering: StopLogging by ci-deploy
HIGH     2026-03-14T02:15:02Z  possible persistence: CreateAccessKey by ci-deploy -> {'userName': 'backup-admin'}
HIGH     2026-03-14T02:16:30Z  activity in unapproved region ap-southeast-1: RunInstances by ci-deploy
HIGH     2026-03-14T02:16:31Z  activity in unapproved region sa-east-1: RunInstances by ci-deploy
events per identity: {'Root': 1, 'ci-deploy': 4, 'arn:aws:sts::111122223333:assumed-role/shop-api/i-0abc': 1}
```

This sequence (a CI user stopping logging, creating keys for another user and launching expensive GPU instances in unused regions) is a typical compromise pattern. In production, write such rules in your SIEM or as EventBridge rules, CloudWatch metric filters, Azure Sentinel analytics rules or Chronicle/SecOps rules; **Sigma** offers a vendor-neutral rule format with many community cloud rules.

## High-value detections to start with

- Root/global admin sign-ins; sign-ins without MFA; impossible travel.
- Changes to logging, threat detection, guardrails, KMS key deletion.
- New users, access keys, role trust changes, external sharing (snapshots, buckets, AMIs).
- Activity in unapproved regions; large instance launches; sudden cost spikes.
- Unusual data access volume from storage and databases.
- Workload credentials used from outside their workload.

## SIEM and response

Centralise logs and findings in a **SIEM** (Microsoft Sentinel, Google Security Operations, Splunk, Elastic, Wazuh, or OpenSearch-based) to correlate cloud, identity, endpoint and network events; route alerts to on-call with runbooks; automate safe first steps (SOAR: disable a key, isolate an instance) with human approval for disruptive actions.

## Common mistakes

- **Trails in one region only**, or logs stored where attackers can delete them.
- **Threat detection enabled in some accounts.**
- **Alerts without owners or runbooks.**
- **Data events off** for buckets holding sensitive data.

## Try it

1. Which CloudTrail events would you alert on immediately in any account? Name five.
2. GuardDuty reports "instance credentials exfiltrated and used outside AWS". What does it mean, and what are your first steps?

Possible answers: 1. Root `ConsoleLogin`; `StopLogging`/`DeleteTrail`; `DeleteDetector` (GuardDuty); `ScheduleKeyDeletion` (KMS); `CreateAccessKey` or `CreateUser` outside automation; `UpdateAssumeRolePolicy` adding external principals; `ModifySnapshotAttribute` sharing snapshots. 2. The temporary credentials of an instance's role were used from an IP outside AWS, which suggests theft (for example via SSRF or a compromised instance). Revoke the role's active sessions (deny tokens issued before now with a policy), investigate CloudTrail for actions by those credentials, isolate and snapshot the instance for forensics, rotate secrets it could access, fix the entry point (SSRF, IMDSv2), and reduce the role's permissions.

## Summary

- Collect control-plane, data-access, network, workload, identity and edge logs organisation-wide into a protected archive.
- Enable managed threat detection everywhere and understand its findings.
- Add your own detections for tampering, persistence, unusual regions, sharing, cost and data access; use a SIEM and runbooks.

## Key terms

- **Audit log:** A record of API and management actions.
- **Data events:** Logs of data reads and writes on resources.
- **Threat detection service:** Managed analysis of logs for malicious activity.
- **SIEM:** Security information and event management.
- **SOAR:** Security orchestration, automation and response.
- **Sigma:** A generic format for detection rules.
