---
title: Drift, operations and team workflows
module: 6
position: 2
minutes: 30
objectives:
  - Detect drift on a schedule and decide how to fix it
  - Upgrade Terraform, providers and modules safely
  - Handle emergencies and failed applies without losing control
  - Run a team workflow with reviews, ownership and documentation
skills: [iac-delivery]
sources:
  - title: "Terraform documentation: Manage resource drift"
    url: https://developer.hashicorp.com/terraform/tutorials/state/resource-drift
  - title: "Terraform documentation: Upgrading provider versions"
    url: https://developer.hashicorp.com/terraform/language/files/dependency-lock#dependency-installation-behavior
  - title: "Google SRE book: Postmortem culture"
    url: https://sre.google/sre-book/postmortem-culture/
---

## Why this matters

Writing the first version of infrastructure code is the easy part. Then come years of operation: someone changes a setting in the console during an outage, a provider releases a breaking version, an apply fails halfway. The habits in this lesson keep the code and reality in agreement over time.

## Detecting drift

**Drift** is when reality no longer matches the code: manual console changes, scripts, other tools, or the provider's own defaults changing.

Run a scheduled plan (for example nightly) for every state:

```bash
terraform plan -detailed-exitcode -input=false
# exit code 0: no changes, 1: error, 2: changes present (drift or unapplied code)
```

Alert the owning team when the exit code is 2. HCP Terraform and similar tools have built-in drift detection.

Deciding what to do:

| Situation | Action |
| --- | --- |
| The manual change was wrong or temporary | Apply the code to restore the intended state |
| The manual change was right (for example an emergency fix) | Update the code to match, then plan shows no changes |
| Another system legitimately changes it (autoscaling size) | `ignore_changes` for that attribute |
| You only need state to match reality | `terraform apply -refresh-only` |

Reduce drift at the source: read-only console access for most people, break-glass roles for emergencies, and cloud audit logs (CloudTrail, Azure Activity Log) to see who changed what.

## Emergencies

During an outage it's sometimes right to change something by hand. Afterwards:

1. Record what was changed (the audit log helps).
2. Bring the code in line within a day, through a normal pull request.
3. Run a plan to confirm no drift remains.

## When an apply fails halfway

Terraform applies resources one by one; a failure leaves some created and others not. State records what succeeded. Usually:

1. Read the error (permissions, quota, an invalid value, an API timeout).
2. Fix the cause in code or permissions.
3. Run plan again: it shows only what's still needed. Apply.

Resources that were created but failed during setup may be marked **tainted** and replaced on the next apply. If the lock is left behind after a crash, release it with `force-unlock` only once you're sure no run is active.

## Upgrades

- **Terraform/OpenTofu version:** pin `required_version`; upgrade one minor version at a time, read the changelog, run plans everywhere and expect no changes.
- **Providers:** pinned with `~>` and the lock file. Upgrade with `terraform init -upgrade` in a branch, review the lock-file diff and the plan. Major versions (for example AWS provider 5 → 6) have upgrade guides; follow them.
- **Modules:** bump versions per environment, dev first.
- Automate version-bump pull requests with Dependabot or Renovate, which understand Terraform files.

## Team workflow

- **Small pull requests**, one concern each, with the plan attached. Reviewers check the plan for destroys and replacements first.
- **CODEOWNERS** so the network team reviews network changes and the data team reviews databases.
- **A README per state**: what it manages, who owns it, how to run it, dependencies on other states.
- **Conventions** written down: naming, tagging, file layout, module versioning.
- **Postmortems** for infrastructure incidents, blameless, with follow-up actions (for example "add `prevent_destroy` to all databases").

## Retiring infrastructure

When a service is no longer needed: back up data, check nothing depends on it (DNS, IAM, other states' data sources), remove `prevent_destroy` deliberately in a reviewed PR, then destroy through the pipeline.

## Common mistakes

- **Ignoring drift alerts** until they pile up and nobody trusts the plans.
- **Upgrading providers in production first.**
- **Re-running apply blindly** after a failure without reading the error.
- **Emergency changes never put back into code.**

## Try it

1. The nightly plan shows that a security group in prod now allows port 22 from `0.0.0.0/0`, which isn't in the code. What do you do?
2. Write a short checklist for upgrading the AWS provider by one major version.

Possible answers: 1. Treat it as a security incident: find who changed it in the audit log and why; if it's not justified, apply the code to remove the rule immediately and check for any access via that port; record it and tighten console permissions. If it was a needed emergency change, replace it with a safer, coded solution (for example Session Manager). 2. Read the upgrade guide and changelog; update the version constraint in a branch; `terraform init -upgrade`; fix deprecations; plan in dev, staging and prod and confirm only expected changes; apply dev first, then staging, then prod; commit the new lock file.

## Summary

- Run scheduled plans with `-detailed-exitcode` to detect drift; fix code or reality deliberately.
- Put emergency changes back into code quickly; restrict console write access.
- After a failed apply: read, fix, re-plan, apply.
- Upgrade tools, providers and modules gradually with pinned versions and automated PRs.
- Small reviewed changes, code owners, documentation and blameless postmortems keep teams effective.

## Key terms

- **Drift detection:** Regularly comparing real infrastructure with code.
- **Detailed exit code:** Plan's exit code 2 meaning changes are present.
- **Break-glass access:** Emergency permissions used rarely and audited.
- **Tainted resource:** A resource marked for replacement after a failed creation.
- **CODEOWNERS:** A file assigning reviewers to parts of a repository.
