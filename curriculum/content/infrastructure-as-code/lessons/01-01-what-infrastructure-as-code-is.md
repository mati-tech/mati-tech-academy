---
title: What infrastructure as code is
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Explain the problems infrastructure as code solves
  - Compare declarative and imperative approaches
  - Name the main tool categories and examples
skills: [infrastructure-as-code]
sources:
  - title: "Kief Morris: Infrastructure as Code"
    url: https://infrastructure-as-code.com/
  - title: "Terraform documentation: What is Terraform?"
    url: https://developer.hashicorp.com/terraform/intro
  - title: "AWS Well-Architected: Operational excellence, perform operations as code"
    url: https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/design-principles.html
---

## Why this matters

Imagine your company's servers, networks and databases were all set up by hand through a web console over three years. The person who did it has left. Production breaks, and nobody knows exactly how it was configured, so nobody can rebuild it. Staging looks "almost the same" as production but behaves differently.

**Infrastructure as code (IaC)** means describing infrastructure (servers, networks, databases, DNS, permissions) in text files that a tool turns into real resources. The files live in Git, so they're versioned, reviewed and repeatable, like application code.

## What IaC gives you

- **Repeatability:** build an identical environment for development, testing or a new region in minutes.
- **Reviewable changes:** every change is a pull request that others can read before it happens.
- **History and rollback:** Git shows who changed what and why, and you can return to a known version.
- **Documentation that's always true:** the code *is* the description of what exists.
- **Disaster recovery:** if a region or account is lost, re-create it from code (data still needs backups).
- **Less drift:** environments don't quietly diverge from each other.

## Declarative vs imperative

- **Imperative** ("how"): a script of steps. "Create a server. Then open port 443. Then…" Running it twice may create two servers.
- **Declarative** ("what"): describe the desired end state. "There should be one server of this size with port 443 open." The tool compares this with reality and works out the steps. Running it twice changes nothing the second time.

That second property, **idempotence**, is central: applying the same code repeatedly gives the same result.

```hcl
# Declarative (Terraform): the desired state
resource "aws_instance" "web" {
  ami           = "ami-0abcdef1234567890"
  instance_type = "t3.micro"
}
```

```bash
# Imperative (a CLI script): steps that run every time
aws ec2 run-instances --image-id ami-0abcdef1234567890 --instance-type t3.micro
```

## Tool categories

| Category | What it does | Examples |
| --- | --- | --- |
| **Provisioning** | Creates and changes infrastructure resources through cloud APIs | Terraform, OpenTofu, Pulumi, AWS CloudFormation, Azure Bicep |
| **Configuration management** | Configures software inside servers (packages, files, services) | Ansible, Chef, Puppet, Salt |
| **Image building** | Bakes ready-made machine or container images | Packer, Dockerfiles |
| **Orchestration manifests** | Desired state for containers | Kubernetes YAML, Helm |

This course uses **Terraform** (and **OpenTofu**, its open-source fork with the same language and commands) for provisioning, because it works with almost every cloud and service, and **Ansible** for configuration.

## Principles to keep in mind

1. **Everything in version control.** No "just this one change in the console".
2. **Small, frequent changes**, reviewed and tested.
3. **Environments built from the same code** with different inputs.
4. **Treat servers as replaceable** ("cattle, not pets"): rebuild rather than hand-fix.
5. **No secrets in code.**

## Common mistakes

- **Mixing console clicks with code**, so reality drifts from the code.
- **Huge, rare changes** instead of small reviewed ones.
- **Thinking IaC backs up data.** It re-creates infrastructure, not the contents of databases.
- **Copy-pasting per environment** instead of reusing code with inputs.

## Try it

1. Your team creates a server for every new client by following a 40-step wiki page. Name three problems and how IaC helps.
2. Is this declarative or imperative: "Ensure the nginx package is installed and the service is running"?

Possible answers: 1. Steps get skipped or done differently (inconsistency), nobody can see what changed (no history or review), and it's slow. With IaC, one reviewed module creates each client's setup identically with a few inputs, in minutes, and Git records every change. 2. Declarative: it describes the desired state; a tool checks and only acts if needed.

## Summary

- IaC describes infrastructure in versioned text files that tools turn into real resources.
- It brings repeatability, review, history, accurate documentation and faster recovery.
- Declarative tools describe the end state and are idempotent.
- Provisioning (Terraform/OpenTofu) and configuration management (Ansible) are complementary.

## Key terms

- **Infrastructure as code:** Managing infrastructure through machine-readable definition files.
- **Declarative:** Describing the desired end state rather than steps.
- **Idempotent:** Giving the same result however many times it's applied.
- **Drift:** Differences between the real infrastructure and its code.
- **Provisioning:** Creating infrastructure resources.
