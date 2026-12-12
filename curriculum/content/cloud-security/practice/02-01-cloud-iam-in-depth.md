---
title: Least-privilege IAM
kind: homework
submit: [link, text]
points: 25
minutes: 180
---

## Task

In your lab account:

1. Create an application role with an overly broad policy (for example `s3:*` on `*`) and use it from a small script that reads one bucket prefix and writes to another.
2. Use access analysis (IAM Access Analyzer policy generation from CloudTrail, or last-accessed information) to produce a least-privilege policy; replace the broad policy and show the script still works.
3. Add conditions: require TLS, restrict to a VPC endpoint or your organisation, and use a tag-based (ABAC) rule for one action.
4. Add a permission boundary to the role and show that attaching AdministratorAccess no longer grants admin.
5. Test five requests with the IAM Policy Simulator (or `aws iam simulate-principal-policy`) and explain each result using the evaluation logic.
6. Replace any access keys used by your script with role assumption or workload identity.

## What to hand in

A link to your policies (JSON or IaC) and a text answer with before/after policies, simulator results with explanations and evidence the script works.

## How it's graded

| Criterion | Points |
| --- | --- |
| Generated least-privilege policy that works | 7 |
| Correct conditions including ABAC | 5 |
| Permission boundary demonstrated | 4 |
| Simulator results explained with evaluation logic | 5 |
| Keys replaced by role-based access | 4 |
