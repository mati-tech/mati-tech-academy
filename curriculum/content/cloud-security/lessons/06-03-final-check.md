---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Assess a cloud environment against a complete security checklist
  - Show the course outcomes in a final quiz
skills: [cloud-identity-security, cloud-threat-detection, cloud-security-posture]
sources:
  - title: "Cloud Security Alliance: Security Guidance"
    url: https://cloudsecurityalliance.org/research/guidance
  - title: "AWS Security Reference Architecture"
    url: https://docs.aws.amazon.com/prescriptive-guidance/latest/security-reference-architecture/welcome.html
---

## You've reached the end

You can now secure a cloud environment end to end: apply shared responsibility, understand how attackers operate, set and enforce a baseline, design least-privilege IAM for people and workloads, protect data, networks, storage and databases, secure VMs, containers, functions, APIs and pipelines, detect threats, respond to incidents, manage posture and meet compliance requirements. The final quiz checks the ideas; the capstone asks you to secure and test a real environment.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Foundations | Apply shared responsibility; map attack paths; define baselines, guardrails and CSPM |
| 2. Identity | Read and evaluate IAM policies; enforce least privilege and JIT access; replace keys with workload identity; manage secrets |
| 3. Data and network | Control keys and encryption; segment networks, filter egress, protect the edge; lock down storage and databases |
| 4. Workloads | Harden VMs and containers; secure Kubernetes, functions and APIs; shift security left in pipelines |
| 5. Detection and response | Collect and protect logs; detect threats; respond to cloud incidents; prioritise findings |
| 6. Compliance | Map controls to frameworks with continuous evidence; analyse breaches |

## A cloud security checklist

```text
Governance  landing zone; accounts per environment; baseline (CIS/provider); guardrails; CSPM with owners
Identity    federation + phishing-resistant MFA; no IAM users/long-lived keys; least privilege; JIT admin; root locked
Workloads   workload identities; IMDSv2; secrets manager; hardened, scanned, signed images; Pod Security; NetworkPolicies
Data        classification; CMKs with separation of duties; TLS; block public access; private databases; immutable backups
Network     tiered subnets; no open admin ports; private endpoints; egress filtering; WAF; DDoS protection; flow logs
Pipelines   IaC/image/secret scanning; policy as code; OIDC; split roles; pinned dependencies; protected environments
Detection   org-wide trails and threat detection; central immutable logs; custom rules; SIEM; routed alerts
Response    IR roles and forensics account; playbooks; exercises; notification procedures
Compliance  mapped controls; in-scope services; automated evidence; scope reduction
```

## Where to go next

- **Security operations and incident response** and **Identity and access management** courses for depth.
- **Cloud Architecture and Design** to build secure-by-design systems.
- Certifications: AWS Certified Security – Specialty, Microsoft Azure Security Engineer (AZ-500), Google Professional Cloud Security Engineer, (ISC)² CCSP, CSA CCSK.
- Practise safely in labs: CloudGoat, flaws.cloud, Azure Goat, GCP Goat; never test systems you don't own.

## Common mistakes to avoid from now on

- Long-lived keys and wildcard permissions.
- Public storage and databases; open admin ports.
- Logs that can be deleted; alerts nobody receives.
- Compliance by screenshot; "the provider handles security".

## Try it

Use Prowler (or your provider's posture tool) on a lab account and compare the results with the checklist above. Pick the five highest-risk gaps and write how you'd close each.

## Summary

- Identity is the perimeter; least privilege and no long-lived keys come first.
- Protect data with key control, private access and immutable backups; segment networks and filter egress.
- Shift security into pipelines, detect with protected logs and routed alerts, and practise incident response.
- Defence in depth across governance, identity, data, network, workloads, detection and compliance.

## Key terms

- **Defence in depth:** Layered, independent security controls.
- **Security baseline:** The minimum required configuration across an organisation.
