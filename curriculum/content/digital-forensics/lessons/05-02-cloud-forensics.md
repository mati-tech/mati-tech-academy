---
title: Cloud forensics
module: 5
position: 2
minutes: 40
objectives:
  - Collect evidence from cloud logs
  - Investigate identity and API activity
  - Preserve cloud evidence
skills: [forensic-artefact-analysis]
sources:
  - title: "AWS CloudTrail user guide: CloudTrail record contents"
    url: https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-record-contents.html
  - title: "AWS Security Incident Response guide"
    url: https://docs.aws.amazon.com/security-ir/latest/userguide/what-is-security-ir.html
  - title: "Microsoft: Microsoft Purview audit log search"
    url: https://learn.microsoft.com/en-us/purview/audit-search
---

## Why this matters

More and more evidence lives in cloud services: virtual machines, storage buckets, SaaS mailboxes, identity providers. There is no disk to pull from a cloud provider's data centre; instead, evidence comes from **control-plane logs** (who called which API), **data-plane logs** (who read which object), identity sign-in logs, and **snapshots** you create yourself. These logs have limited retention and some aren't enabled by default, so cloud investigations are won or lost by what was configured before the incident.

## Cloud evidence sources

| Source | AWS | Azure / Microsoft 365 | Google Cloud |
|---|---|---|---|
| API activity (control plane) | CloudTrail management events | Activity log, Entra ID audit logs | Cloud Audit Logs (Admin Activity) |
| Data access | CloudTrail data events, S3 server access logs | Storage logs, Purview audit (mailbox access) | Data Access audit logs |
| Sign-ins | CloudTrail ConsoleLogin, IAM Identity Center | Entra ID sign-in logs | Cloud Identity / Workspace login audit |
| Network | VPC Flow Logs, GuardDuty | NSG flow logs, Defender | VPC Flow Logs, Security Command Center |
| Hosts | EBS snapshots, memory via agents | Disk snapshots | Persistent disk snapshots |

**Shared responsibility** applies to evidence: providers log their side if enabled; you must turn on logging, set retention, protect logs from deletion (a separate log archive account, object lock), and acquire host evidence yourself.

## Investigating an access key compromise

The example analyses CloudTrail-style records (the JSON fields are those AWS uses) from an incident where a developer's access key leaked:

```python
import json
from collections import Counter
records = [
 {"eventTime": "2026-11-26T22:03:11Z", "eventName": "GetCallerIdentity", "userIdentity": {"type": "IAMUser", "userName": "dev-ana", "accessKeyId": "AKIAEXAMPLE7Q2"}, "sourceIPAddress": "203.0.113.50", "userAgent": "aws-cli/2.15"},
 {"eventTime": "2026-11-26T22:03:40Z", "eventName": "ListBuckets", "userIdentity": {"type": "IAMUser", "userName": "dev-ana", "accessKeyId": "AKIAEXAMPLE7Q2"}, "sourceIPAddress": "203.0.113.50", "userAgent": "aws-cli/2.15"},
 {"eventTime": "2026-11-26T22:05:02Z", "eventName": "CreateAccessKey", "userIdentity": {"type": "IAMUser", "userName": "dev-ana", "accessKeyId": "AKIAEXAMPLE7Q2"}, "sourceIPAddress": "203.0.113.50", "userAgent": "aws-cli/2.15", "requestParameters": {"userName": "backup-svc"}},
] + [
 {"eventTime": f"2026-11-26T22:{10 + i // 60:02d}:{i % 60:02d}Z", "eventName": "GetObject", "userIdentity": {"type": "IAMUser", "userName": "backup-svc", "accessKeyId": "AKIAEXAMPLE9X1"}, "sourceIPAddress": "203.0.113.50", "userAgent": "aws-cli/2.15",
  "requestParameters": {"bucketName": "customer-exports", "key": f"exports/2026/batch-{i:04d}.csv.gz"}} for i in range(240)
] + [
 {"eventTime": "2026-11-26T22:31:20Z", "eventName": "StopLogging", "userIdentity": {"type": "IAMUser", "userName": "backup-svc", "accessKeyId": "AKIAEXAMPLE9X1"}, "sourceIPAddress": "203.0.113.50", "userAgent": "aws-cli/2.15", "requestParameters": {"name": "org-trail"}},
 {"eventTime": "2026-11-27T08:02:44Z", "eventName": "ConsoleLogin", "userIdentity": {"type": "IAMUser", "userName": "dev-ana"}, "sourceIPAddress": "198.51.100.23", "userAgent": "Mozilla/5.0", "additionalEventData": {"MFAUsed": "Yes"}},
]
usual_ips = {"198.51.100.23"}                                   # the developer's normal office address
by_ip = Counter(r["sourceIPAddress"] for r in records)
print("events by source IP:", dict(by_ip))
suspicious = [r for r in records if r["sourceIPAddress"] not in usual_ips]
print(f"\nfirst activity from unknown IP: {suspicious[0]['eventTime']} {suspicious[0]['eventName']} using key {suspicious[0]['userIdentity']['accessKeyId']} ({suspicious[0]['userIdentity']['userName']})")
for r in suspicious:
    if r["eventName"] in ("CreateAccessKey", "StopLogging", "DeleteTrail", "PutBucketPolicy", "AttachUserPolicy"):
        print(f"{r['eventTime']}  {r['eventName']:16} by {r['userIdentity']['userName']:10} params={json.dumps(r.get('requestParameters', {}))}")
reads = [r for r in suspicious if r["eventName"] == "GetObject"]
print(f"\nGetObject calls: {len(reads)} objects from bucket {reads[0]['requestParameters']['bucketName']}, "
      f"{reads[0]['eventTime']} to {reads[-1]['eventTime']}")
print("keys used by the attacker:", sorted({r['userIdentity']['accessKeyId'] for r in suspicious}))
```

```text
events by source IP: {'203.0.113.50': 244, '198.51.100.23': 1}

first activity from unknown IP: 2026-11-26T22:03:11Z GetCallerIdentity using key AKIAEXAMPLE7Q2 (dev-ana)
2026-11-26T22:05:02Z  CreateAccessKey  by dev-ana    params={"userName": "backup-svc"}
2026-11-26T22:31:20Z  StopLogging      by backup-svc params={"name": "org-trail"}

GetObject calls: 240 objects from bucket customer-exports, 2026-11-26T22:10:00Z to 2026-11-26T22:13:59Z
keys used by the attacker: ['AKIAEXAMPLE7Q2', 'AKIAEXAMPLE9X1']
```

The developer's key was used from an unknown IP to check its identity, list buckets and **create a new key for another user** (persistence); that second key downloaded 240 export files, then **stopped CloudTrail logging**. The real developer's next sign-in came the next morning from the usual IP with MFA. Note that `GetObject` events appear only if **S3 data events** were enabled for that bucket; without them, the download would be invisible in CloudTrail (S3 server access logs or VPC flow volume might still show it). After `StopLogging`, the trail went silent: check other sources (organisation trails in a separate account, GuardDuty findings, billing and access logs) for what happened next.

## Preserving cloud evidence

- **Export logs** immediately to protected storage with hashes, and extend retention.
- **Snapshot** affected disks (EBS, managed disks) and keep them in a forensic account; capture memory with an agent before stopping instances.
- **Isolate** rather than terminate (security groups that block traffic, tags, revoking sessions) so evidence remains.
- **Revoke and rotate** compromised credentials, after recording their activity.
- **Document** API calls you make during the response; they appear in the logs too.
- For SaaS (Microsoft 365, Google Workspace), use built-in eDiscovery and audit exports; for data held by providers, use legal process.

## Common mistakes

- **Logging not enabled** (data events, mailbox auditing) before an incident.
- **Short retention** that deletes evidence before discovery.
- **Terminating instances**, destroying disks and memory.
- **Logs stored where attackers can delete them.**
- **Forgetting identity providers** (SSO sign-in logs) and other regions or accounts.

## Try it

GuardDuty alerts on an EC2 instance communicating with a known cryptomining pool. Write your first six actions to preserve evidence and contain the incident.

Possible answer: (1) record the alert and instance details (ID, account, region, IAM role, tags); (2) capture memory with an installed agent or SSM-run tool, hash it; (3) snapshot all attached volumes and copy the snapshots to a forensic account; (4) isolate the instance with a restrictive security group (don't terminate), and detach or limit its IAM role; (5) export CloudTrail, VPC Flow Logs and instance logs for the relevant period to protected storage; (6) review CloudTrail for how the instance was launched or accessed and whether its role credentials were used elsewhere (calls from IPs outside AWS using the role's session).

## Summary

- Cloud evidence comes from control-plane, data-plane, identity and network logs plus snapshots you create.
- Investigate identity and API activity: unknown IPs, new keys, permission changes, data access and logging changes.
- Preserve by exporting logs, snapshotting, isolating rather than terminating, and protecting logs in separate accounts; enable logging before you need it.

## Key terms

- **Control plane / data plane:** Management API activity / access to the data itself.
- **CloudTrail:** AWS service recording API calls.
- **Data events:** Logged object-level access (for example S3 GetObject).
- **Snapshot:** A point-in-time copy of a cloud disk.
- **Shared responsibility model:** Division of security duties between provider and customer.
