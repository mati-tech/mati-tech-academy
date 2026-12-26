---
title: Cloud and API testing
module: 5
position: 2
minutes: 40
objectives:
  - Test APIs for common flaws
  - Review cloud configurations
  - Respect provider testing policies
skills: [pentest-discovery-exploitation]
sources:
  - title: "OWASP API Security Top 10 (2023)"
    url: https://owasp.org/API-Security/editions/2023/en/0x11-t10/
  - title: "AWS: Penetration testing policy"
    url: https://aws.amazon.com/security/penetration-testing/
  - title: "Microsoft: Penetration testing rules of engagement (Microsoft Cloud)"
    url: https://www.microsoft.com/en-us/msrc/pentest-rules-of-engagement
---

## Why this matters

Modern applications are mostly APIs running in the cloud: mobile apps, single-page web apps and partners all call JSON endpoints, and the infrastructure behind them is defined by cloud configurations. The most damaging cloud incidents usually come not from hacking the provider but from **customer misconfigurations**: a public storage bucket, an over-permissive IAM role, an API that returns more data than the app displays. Testing them needs API-specific techniques and a careful reading of what the provider allows.

## API testing

The OWASP API Security Top 10 (2023) highlights: broken object level authorisation (BOLA, the API version of IDOR), broken authentication, broken object property level authorisation (excessive data exposure and mass assignment), unrestricted resource consumption, broken function level authorisation, unrestricted access to sensitive business flows, SSRF, security misconfiguration, improper inventory management (old API versions still running) and unsafe consumption of third-party APIs.

Practical steps: get the API specification (OpenAPI/Swagger, GraphQL introspection, or reconstruct it from proxy traffic); test every endpoint with each role and no auth; compare responses with what the UI shows; try old versions (`/v1/` when the app uses `/v3/`); check rate limits on expensive operations.

## Reviewing a cloud configuration

With read-only credentials (a common grey box setup), much cloud testing is configuration review, done with tools like Prowler, ScoutSuite or Steampipe. The example checks two exported configurations: an IAM policy and a storage bucket's settings, plus an API response for excessive data:

```python
import json
policy = json.loads("""{"Version": "2012-10-17", "Statement": [
  {"Effect": "Allow", "Action": "s3:GetObject", "Resource": "arn:aws:s3:::shop-images/*"},
  {"Effect": "Allow", "Action": ["iam:PassRole", "ec2:RunInstances"], "Resource": "*"},
  {"Effect": "Allow", "Action": "s3:*", "Resource": "*"}]}""")
bucket = {"name": "shop-exports", "public_access_block": {"BlockPublicAcls": False, "RestrictPublicBuckets": False},
          "acl_grants": [{"grantee": "AllUsers", "permission": "READ"}], "versioning": "Suspended"}
api_response = {"id": 5521, "name": "Ana K.", "avatar": "/img/5521.png", "email": "ana@example.com",
                "password_hash": "$2b$12$Q9...", "is_admin": False, "last_login_ip": "203.0.113.7"}
ui_fields = {"id", "name", "avatar"}

for st in policy["Statement"]:
    acts = st["Action"] if isinstance(st["Action"], list) else [st["Action"]]
    if any(a.endswith("*") for a in acts) and st["Resource"] == "*": print("[HIGH] wildcard actions on all resources:", acts)
    if "iam:PassRole" in acts and st["Resource"] == "*": print("[HIGH] iam:PassRole on * with ec2:RunInstances: can launch instances with any role (privilege escalation)")
if any(g["grantee"] == "AllUsers" for g in bucket["acl_grants"]) and not bucket["public_access_block"]["RestrictPublicBuckets"]:
    print(f"[CRITICAL] bucket {bucket['name']} is readable by anyone on the internet")
if bucket["versioning"] != "Enabled": print(f"[LOW] bucket {bucket['name']} has versioning {bucket['versioning'].lower()}: overwritten or deleted objects can't be recovered")
extra = sorted(set(api_response) - ui_fields)
print("[HIGH] API returns fields the UI never shows:", extra)
```

```text
[HIGH] iam:PassRole on * with ec2:RunInstances: can launch instances with any role (privilege escalation)
[HIGH] wildcard actions on all resources: ['s3:*']
[CRITICAL] bucket shop-exports is readable by anyone on the internet
[LOW] bucket shop-exports has versioning suspended: overwritten or deleted objects can't be recovered
[HIGH] API returns fields the UI never shows: ['email', 'is_admin', 'last_login_ip', 'password_hash']
```

The policy grants `s3:*` everywhere (any bucket, including deletion) and allows passing any role to new instances, a known escalation path to higher privileges. The exports bucket is public. The profile API returns the email, password hash and last login IP although the UI only shows a name and avatar: excessive data exposure that any user can harvest. (Modern S3 buckets block public access by default; legacy and misconfigured ones remain common.)

## Provider policies

Each provider publishes what customers may test. AWS permits testing many services without prior approval but prohibits DNS zone walking via Route 53, denial of service and flooding; Microsoft and Google publish similar rules. You may test **your client's resources**, never the provider's underlying infrastructure or other tenants. SaaS products (Salesforce, Microsoft 365) usually need specific permission or limit what's allowed. Record the policy version you followed.

## Common mistakes

- **Testing only through the UI**, missing API-only functions and data.
- **Ignoring old API versions** and staging endpoints.
- **Breaking provider rules** (load testing or DoS without approval).
- **Overlooking identity**: IAM misconfigurations are often the critical finding.
- **Testing resources** that belong to another tenant or the provider.

## Try it

A GraphQL API answers introspection queries in production. Why is that worth reporting, and what else would you test?

Possible answer: introspection reveals the complete schema (types, fields, mutations, including admin or internal ones), making it easy to find sensitive fields and unprotected operations; it's often disabled in production. Then test: authorisation on each query and mutation (BOLA via IDs in arguments), field-level authorisation (can a user query `user { passwordHash }`?), query depth and batching limits (resource consumption via deeply nested queries or many aliased operations), and injection in arguments.

## Summary

- APIs need endpoint-by-endpoint testing against the OWASP API Top 10, especially object, property and function level authorisation.
- Cloud testing is largely configuration review: IAM policies, storage exposure, encryption, logging, with tools like Prowler and ScoutSuite.
- Follow each provider's testing policy and test only the client's own resources.

## Key terms

- **BOLA:** Broken object level authorisation in APIs.
- **Excessive data exposure:** APIs returning more data than needed.
- **IAM policy:** Rules defining what cloud identities may do.
- **iam:PassRole:** Permission to give a role to a service, a common escalation path.
- **Introspection:** GraphQL's ability to describe its own schema.
