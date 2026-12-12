---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Plan a complete infrastructure-as-code project
  - Show the course outcomes in a final quiz
skills: [infrastructure-as-code, terraform-state-modules, configuration-management, iac-delivery]
sources:
  - title: "Terraform documentation"
    url: https://developer.hashicorp.com/terraform/docs
  - title: "Ansible documentation"
    url: https://docs.ansible.com/
---

## You've reached the end

You began with the idea that infrastructure can be code. Now you can write Terraform configurations with variables, loops and modules, manage state safely across environments, build secure cloud networks and servers, import what already exists, configure servers with Ansible, bake images, and deliver all of it through tested, reviewed pipelines. This lesson reviews the course; the final quiz checks it, and the capstone puts it into practice.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Foundations | Explain IaC, declarative tools and idempotence; read plans; run init, plan, apply, destroy |
| 2. Language | Use typed variables, locals, outputs, `for_each`, `for` expressions, conditions, data sources and lifecycle rules |
| 3. State and modules | Use remote, locked state; write and version modules; separate environments and layers |
| 4. Real infrastructure | Build a VPC and servers; keep secrets out of code and state; scan and enforce policy; import and refactor |
| 5. Configuration | Write inventories, playbooks, templates and roles; use Vault; combine Terraform, Ansible and Packer |
| 6. Delivery | Test with `terraform test` and scanners; plan on PRs and apply from pipelines; handle drift, failures and upgrades |

## The whole picture in one repository

```text
infra/
├── modules/
│   ├── network/          # VPC, subnets, routes (versioned, tested)
│   ├── web-service/      # autoscaling group, load balancer, security groups
│   └── database/         # RDS with managed password, encryption, prevent_destroy
├── envs/
│   ├── dev/{10-network,20-data,30-apps}/
│   └── prod/{10-network,20-data,30-apps}/   # own backend keys, tfvars, approvals
├── ansible/
│   ├── inventory.aws_ec2.yml
│   ├── site.yml
│   └── roles/{common,nginx,app}/
├── packer/web.pkr.hcl
├── policy/               # OPA/Conftest rules
└── .github/workflows/    # fmt, validate, tflint, checkov, test, plan on PR; apply on main with approval
```

Check you can explain each part: why the database is in its own layer with `prevent_destroy`; why prod has separate state and a stricter role; how the web image is built and rolled out; how a pull request becomes a production change; and what the nightly drift check does.

## Where to go next

- **Kubernetes fundamentals** and **GitOps** (Argo CD, Flux) for container platforms.
- **CI/CD pipelines** and **monitoring and observability** for the rest of the delivery chain.
- **Cloud architecture and security** for designing what you build with code.
- Certifications such as HashiCorp Terraform Associate or Red Hat's Ansible exams, if useful for your career.

## Common mistakes to avoid from now on

- Console changes that never reach code.
- Secrets in Git, tfvars or images; long-lived keys in CI.
- One giant state; unpinned providers and modules.
- Applying without reading the plan, especially destroys and replacements.

## Try it

Draw (on paper or in a diagram tool) the flow from a developer's commit to a production change for the repository above, including every check, the roles used and where humans approve.

## Summary

- Infrastructure lives in versioned, reviewed code; tools plan and apply the difference.
- State is shared, locked, protected and split; modules standardise patterns; environments differ only in inputs.
- Ansible configures, Packer bakes, Terraform provisions; tags connect them.
- Pipelines test, scan, plan, approve and apply; drift checks and good habits keep code and reality aligned.

## Key terms

- **GitOps:** Operating infrastructure and applications from Git as the single source of truth, applied automatically.
- **Infrastructure pipeline:** The automated path from commit to applied infrastructure change.
