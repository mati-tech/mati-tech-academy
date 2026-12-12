---
title: "Case study: analysing a cloud breach"
module: 6
position: 2
minutes: 30
objectives:
  - Reconstruct an attack path from evidence in cloud logs
  - Identify the control failures at each step
  - Propose layered controls that would have prevented, detected or limited the breach
skills: [cloud-threat-detection, cloud-identity-security]
sources:
  - title: "MITRE ATT&CK: Cloud matrix"
    url: https://attack.mitre.org/matrices/enterprise/cloud/
  - title: "AWS Security Incident Response Guide"
    url: https://docs.aws.amazon.com/whitepapers/latest/aws-security-incident-response-guide/aws-security-incident-response-guide.html
---

## Why this matters

Analysing a breach step by step is the best way to see how individual weaknesses combine and which controls actually matter. This fictional case is built from patterns seen in many real incidents.

## The scenario

**EduPay** runs a school-fees payment platform on AWS. On a Monday, the finance team notices a $46,000 cloud bill forecast instead of the usual $3,000. A security engineer starts investigating.

## The evidence

```text
CloudTrail (selected events, UTC)
Fri 21:40  ListBuckets, ListUsers, ListRoles            user: legacy-reports  ip: 185.220.x.x (Tor exit)  agent: python boto3
Fri 21:44  GetObject x 1,830 on s3://edupay-exports/*   user: legacy-reports
Fri 21:52  CreateAccessKey (for user: backup-admin)     user: legacy-reports  (legacy-reports has iam:* "temporary, 2023")
Fri 21:53  AttachUserPolicy AdministratorAccess → backup-admin   user: legacy-reports
Sat 02:10  RunInstances x 40 (g5.12xlarge) in us-east-2, ap-south-1   user: backup-admin
Sat 02:15  StopLogging attempt in eu-central-1 → AccessDenied (SCP)  user: backup-admin
Sat 02:20  ModifySnapshotAttribute (share db snapshot with account 9999…)  user: backup-admin
GuardDuty (Sat 02:30): CryptoCurrency:EC2/BitcoinTool.B!DNS in us-east-2 — finding not routed to anyone

GitHub: legacy-reports access key committed in a public repo "edupay-scripts" on Thursday 16:05
```

## Reconstructing the attack

| Step | ATT&CK tactic | What happened | Control failure |
| --- | --- | --- | --- |
| 1 | Initial access | Long-lived key of an IAM user committed to a public repository; found by scanners | Long-lived keys; no secret scanning/push protection; public repo with internal scripts |
| 2 | Discovery | Enumerated buckets, users, roles via Tor | No alert on API use from anonymising networks for this user |
| 3 | Collection / exfiltration | Downloaded 1,830 export files with parent and student data | `legacy-reports` could read all exports; no data-event monitoring; exports kept beyond need |
| 4 | Persistence / privilege escalation | Created a key for `backup-admin` and attached admin | Excessive `iam:*` "temporary" permission never removed; IAM users still used |
| 5 | Impact (resource hijacking) | 40 GPU instances in unused regions for crypto-mining | No region guardrail; no service quotas or budget alerts acted on |
| 6 | Defence evasion (failed) | Tried to stop CloudTrail; blocked by SCP | **This control worked** |
| 7 | Exfiltration | Shared a database snapshot with an external account | No guardrail or alert on snapshot sharing |
| 8 | Detection gap | GuardDuty detected mining but alerts weren't routed | Findings with no owner or on-call |

## Response

1. Deactivate both keys; revoke sessions; disable the IAM users.
2. Terminate attacker instances (after snapshotting one for evidence); check all regions.
3. Remove the snapshot share; check whether the external account copied it (it likely did); treat the database contents as exposed.
4. Search for further persistence (other keys, roles, Lambda functions, trust policy changes).
5. Data breach process: legal assessment, regulator and parent notifications as required by law, support for affected families.
6. Ask the provider for billing relief; document everything.

## What would have stopped it

**Prevent:**
- No IAM users or long-lived keys (OIDC for automation, Identity Center for people); secret scanning with push protection.
- Least privilege for reporting (read only the needed prefix); no `iam:*` for anyone but break-glass.
- SCPs: deny unused regions, deny snapshot sharing outside the organisation, deny IAM user/key creation, protect logging (which already worked).
- Data minimisation: delete old exports; encrypt exports with a CMK the reporting role can't misuse broadly.

**Detect:**
- GuardDuty and Security Hub findings routed to on-call with severity-based paging.
- Custom detections: API calls from Tor, `CreateAccessKey` for another user, admin policy attachments, snapshot sharing, mass `GetObject`.
- Budget and cost anomaly alerts to people who act on them.

**Limit:**
- Service quotas for GPU instances; immutable backups in a separate account; separate accounts for data exports.

The lesson: **no single control was enough, but almost any one of several would have broken the chain.** Defence in depth works.

## Common mistakes in breach analysis

- **Stopping at the first cause** (the leaked key) and missing the IAM and detection failures.
- **Blaming the developer** instead of fixing the process that allowed long-lived keys.
- **Ignoring what worked**, which shows where investment paid off.

## Try it

1. Which three controls would you implement first at EduPay, and why?
2. Map steps 2, 4 and 7 to specific detection rules you'd write.

Possible answers: 1. Eliminate IAM users and long-lived keys in favour of federation and OIDC (removes the initial access path); least-privilege review removing `iam:*` and narrowing data access (limits escalation and exfiltration); routing GuardDuty/Security Hub findings and cost anomalies to on-call (detects within minutes). Region and snapshot-sharing SCPs are close behind. 2. Step 2: alert on API calls by any IAM user from Tor/anonymous IP ranges or new countries/user agents. Step 4: alert on `CreateAccessKey` where the target user differs from the caller, and on `AttachUserPolicy`/`AttachRolePolicy` with AdministratorAccess. Step 7: alert on `ModifySnapshotAttribute` / `ModifyDBSnapshotAttribute` adding an account outside the organisation (and block it with an SCP).

## Summary

- Breaches chain simple weaknesses: leaked keys, excessive permissions, missing guardrails and unrouted alerts.
- Map each step to tactics and control failures; note controls that worked.
- Respond by containing, hunting persistence, handling the data breach obligations and fixing root causes.
- Layered prevention, detection and limitation breaks attack chains.

## Key terms

- **Attack chain:** The sequence of steps in an attack.
- **Resource hijacking:** Using a victim's resources, for example for crypto-mining.
- **Defence in depth:** Multiple independent layers of controls.
- **Root cause analysis:** Finding the underlying reasons an incident happened.
