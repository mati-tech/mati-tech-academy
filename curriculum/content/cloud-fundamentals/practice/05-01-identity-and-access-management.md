---
title: Least-privilege access
kind: homework
submit: text
points: 15
minutes: 75
---

## Task

1. Write a policy (for AWS, or the equivalent role assignments in Azure or Google Cloud) for an application that:
   - reads and writes objects only under the prefix `invoices/` in the bucket `acme-docs-prod`,
   - lists only that prefix,
   - reads one secret named `prod/invoice-app/db`.
   Explain each statement.
2. Explain how the application, running in a container or VM, should receive these permissions without access keys.
3. A developer proposes `"Action": "s3:*", "Resource": "*"` "to save time". Explain three concrete risks.
4. Describe how a GitHub Actions workflow should deploy to the cloud without stored access keys.
5. Write a five-step response plan for "an access key was found in a public repository".
6. Optional: create the policy in a test account and test it with the CLI (an allowed and a denied request).

## What to hand in

The policy, your explanations and plans, and (optionally) the test output.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct, narrowly scoped policy | 5 |
| Correct use of roles for the workload | 2 |
| Three concrete risks of wildcards | 3 |
| Correct OIDC-based CI approach | 2 |
| Sound leaked-key response | 3 |
