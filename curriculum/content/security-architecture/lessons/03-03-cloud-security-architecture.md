---
title: Cloud security architecture
module: 3
position: 3
minutes: 40
objectives:
  - Apply the shared responsibility model
  - Design secure landing zones
  - Use guardrails and policy as code
skills: [security-architecture-design, security-architecture-assurance]
sources:
  - title: "AWS Security Reference Architecture"
    url: https://docs.aws.amazon.com/prescriptive-guidance/latest/security-reference-architecture/welcome.html
  - title: "CIS Benchmarks for cloud providers"
    url: https://www.cisecurity.org/cis-benchmarks
  - title: "Open Policy Agent documentation"
    url: https://www.openpolicyagent.org/docs/latest/
---

## Why this matters

Cloud breaches are rarely caused by the provider being hacked; they come from customers' configuration: public storage buckets, over-privileged roles, exposed management interfaces, leaked access keys. The cloud makes it easy to create infrastructure quickly, which also makes it easy to create insecure infrastructure quickly. Architecture provides the structure (accounts, networks, identities, logging) and **guardrails** that keep hundreds of teams and thousands of resources safe by default.

## Shared responsibility

| Layer | IaaS (VMs) | PaaS (managed DB, functions) | SaaS |
|---|---|---|---|
| Physical, hypervisor | Provider | Provider | Provider |
| OS patching | **Customer** | Provider | Provider |
| Application and code | **Customer** | **Customer** | Provider |
| Identity and access configuration | **Customer** | **Customer** | **Customer** |
| Data classification and protection | **Customer** | **Customer** | **Customer** |
| Network configuration | **Customer** | Shared | Provider |

Identity, configuration and data always remain the customer's responsibility. (The Cloud Security course goes deeper into each provider's controls.)

## Landing zones

A **landing zone** is the pre-built, secure foundation new workloads land in:

- **Account/subscription/project structure**: separate accounts per environment and workload, plus dedicated security (logging, security tooling) and shared services accounts; organisation-level policies.
- **Identity**: SSO from the corporate IdP, roles per job function, no long-lived user access keys, break-glass procedures.
- **Network**: hub-and-spoke or similar topology, private subnets by default, centralised egress and inspection, private endpoints for managed services.
- **Logging**: audit logs (CloudTrail, Activity Log), flow logs and configuration history sent to a separate, immutable log archive account.
- **Security services**: threat detection, configuration assessment (CSPM), vulnerability scanning, key management.
- **Guardrails**: preventive (organisation policies that forbid disabling logging, creating public buckets, using unapproved regions) and detective (rules that flag misconfigurations).

In Russia, many organisations use domestic clouds (Yandex Cloud, VK Cloud, SberCloud/Cloud.ru, Selectel) for data localisation; the same principles apply.

## Policy as code

Check infrastructure definitions before they're deployed, and running resources continuously, with rules written as code:

```python
resources = [  # simplified output of `terraform show -json` or a cloud inventory
    {"type": "bucket", "name": "prod-invoices", "public": False, "encrypted": True, "versioning": True, "tags": {"owner": "billing", "data": "confidential"}},
    {"type": "bucket", "name": "marketing-site", "public": True, "encrypted": True, "versioning": False, "tags": {"owner": "marketing", "data": "public"}},
    {"type": "bucket", "name": "tmp-export-2026", "public": True, "encrypted": False, "versioning": False, "tags": {}},
    {"type": "security_group", "name": "db-sg", "ingress": [{"port": 5432, "cidr": "10.2.0.0/16"}]},
    {"type": "security_group", "name": "debug-sg", "ingress": [{"port": 22, "cidr": "0.0.0.0/0"}, {"port": 3389, "cidr": "0.0.0.0/0"}]},
    {"type": "role", "name": "ci-deploy", "actions": ["ecs:UpdateService", "ecr:PushImage"], "resources": ["arn:...:service/orders"]},
    {"type": "role", "name": "legacy-admin", "actions": ["*"], "resources": ["*"]},
]

def rules(r):
    if r["type"] == "bucket":
        if r["public"] and r["tags"].get("data") != "public": yield "public bucket not classified as public data"
        if not r["encrypted"]: yield "bucket not encrypted"
        if r["tags"].get("data") == "confidential" and not r["versioning"]: yield "confidential bucket without versioning"
        if "owner" not in r["tags"]: yield "missing owner tag"
    if r["type"] == "security_group":
        for rule in r["ingress"]:
            if rule["cidr"] == "0.0.0.0/0" and rule["port"] in (22, 3389, 5432):
                yield f"port {rule['port']} open to the internet"
    if r["type"] == "role" and "*" in r["actions"] and "*" in r["resources"]:
        yield "wildcard admin permissions"

failed = 0
for r in resources:
    problems = list(rules(r))
    failed += bool(problems)
    print(f"{r['type']:14} {r['name']:16} " + ("PASS" if not problems else "FAIL: " + "; ".join(problems)))
print(f"\n{failed} of {len(resources)} resources violate policy -> block the deployment in CI")
```

```text
bucket         prod-invoices    PASS
bucket         marketing-site   PASS
bucket         tmp-export-2026  FAIL: public bucket not classified as public data; bucket not encrypted; missing owner tag
security_group db-sg            PASS
security_group debug-sg         FAIL: port 22 open to the internet; port 3389 open to the internet
role           ci-deploy        PASS
role           legacy-admin     FAIL: wildcard admin permissions

3 of 7 resources violate policy -> block the deployment in CI
```

Real tools (Open Policy Agent with Conftest, Checkov, tfsec/Trivy, cloud-native policy services) apply hundreds of such rules; run them in CI to block bad changes, and in production to catch drift.

## Common mistakes

- **One account for everything**, so a compromise reaches all workloads.
- **Long-lived access keys** for users and pipelines.
- **Logs in the same account** an attacker can control.
- **Detective-only controls**, finding problems after data is exposed.
- **Manual console changes** bypassing infrastructure as code and reviews.

## Try it

Design guardrails for a company moving 30 teams to the cloud, where data must stay in Russia and teams want autonomy.

Possible answer: landing zone with an account per team per environment, created by automation; organisation policies preventing resource creation outside approved Russian regions, disabling of audit logging, public storage (except a marketing account), and user access keys; SSO with roles; centralised immutable logs in a security account; private networking by default with central egress; policy-as-code checks in every team's CI (encryption, tagging, no open management ports, no wildcard roles) and continuous CSPM in production; teams free to choose services within these guardrails; exceptions through a fast, recorded process.

## Summary

- In every cloud model, identity, configuration and data remain the customer's responsibility.
- Build landing zones with account separation, SSO-based identity, private networking, centralised immutable logging, security services and guardrails.
- Use policy as code in CI and continuous assessment to prevent and detect misconfigurations at scale.

## Key terms

- **Shared responsibility model:** Division of security duties between provider and customer.
- **Landing zone:** A pre-configured secure foundation for cloud workloads.
- **Guardrail:** A preventive or detective control applied across accounts.
- **CSPM:** Cloud security posture management.
- **Policy as code:** Security rules expressed and enforced as code.
- **Drift:** Running configuration diverging from the approved definition.
