---
title: Images, Terraform and Ansible together
module: 5
position: 3
minutes: 25
objectives:
  - Combine provisioning and configuration management in one workflow
  - Explain mutable and immutable infrastructure
  - Build golden images with Packer
  - Choose the right tool for each layer
skills: [configuration-management, infrastructure-as-code]
sources:
  - title: "Packer documentation"
    url: https://developer.hashicorp.com/packer/docs
  - title: "Ansible documentation: Amazon EC2 dynamic inventory"
    url: https://docs.ansible.com/ansible/latest/collections/amazon/aws/aws_ec2_inventory.html
  - title: "Martin Fowler: Immutable Server"
    url: https://martinfowler.com/bliki/ImmutableServer.html
---

## Why this matters

Terraform is good at creating resources, Ansible at configuring them, and images at starting them fast. Teams get into trouble when the tools overlap or hand off badly: Terraform running long shell scripts, Ansible creating cloud resources, or servers that slowly diverge after years of patches. This lesson shows clean ways to combine them.

## Pattern 1: Terraform creates, Ansible configures

1. Terraform creates servers and **tags** them (`role = web`, `environment = prod`).
2. Ansible's **dynamic inventory** finds them by tag:

```yaml
# inventory.aws_ec2.yml
plugin: amazon.aws.aws_ec2
regions: [eu-central-1]
filters:
  tag:environment: prod
  instance-state-name: running
keyed_groups:
  - key: tags.role
    prefix: role
```

3. The pipeline runs `terraform apply`, then `ansible-playbook -i inventory.aws_ec2.yml site.yml`, which targets groups such as `role_web`.

Hand-off through tags (or Terraform outputs) keeps the tools independent. Avoid having Terraform run Ansible through `local-exec` provisioners: failures are hard to retry, and provisioners are a last resort in Terraform.

This is **mutable** infrastructure: servers are long-lived and changed in place by re-running Ansible.

## Pattern 2: immutable infrastructure with golden images

Instead of changing servers, **bake** everything into an image, then replace servers with new ones built from a new image:

```hcl
# web.pkr.hcl (Packer)
packer {
  required_plugins {
    amazon  = { source = "github.com/hashicorp/amazon", version = "~> 1.3" }
    ansible = { source = "github.com/hashicorp/ansible", version = "~> 1.1" }
  }
}

source "amazon-ebs" "web" {
  region        = "eu-central-1"
  instance_type = "t3.micro"
  ssh_username  = "ubuntu"
  ami_name      = "academy-web-{{timestamp}}"
  source_ami_filter {
    filters     = { name = "ubuntu/images/hvm-ssd-gp3/ubuntu-noble-24.04-amd64-server-*" }
    owners      = ["099720109477"]
    most_recent = true
  }
}

build {
  sources = ["source.amazon-ebs.web"]
  provisioner "ansible" {
    playbook_file = "./site.yml"
  }
}
```

`packer build web.pkr.hcl` starts a temporary server, runs the Ansible playbook, saves an image (AMI) and deletes the temporary server. Terraform then uses the new image ID, typically in an **autoscaling group** with a rolling **instance refresh**.

| | Mutable (configure in place) | Immutable (replace) |
| --- | --- | --- |
| Changes | Re-run Ansible on existing servers | Build a new image, roll out new servers |
| Drift | Possible over time | Very little: servers are never changed |
| Rollback | Re-run an older playbook (may not undo everything) | Deploy the previous image |
| Speed of change | Fast for small changes | Slower build, very predictable |
| Good for | Long-lived servers, legacy, network devices, Windows servers | Stateless web/app tiers, autoscaling |

**Containers** take the immutable idea further: the Dockerfile is the image recipe, and orchestrators replace containers instead of patching them.

## Which tool for which job?

| Layer | Typical tool |
| --- | --- |
| Accounts, networks, DNS, databases, clusters, IAM | Terraform / OpenTofu |
| Machine images | Packer (+ Ansible), or Dockerfiles for containers |
| OS and app configuration on long-lived servers, network devices | Ansible |
| First-boot settings (hostname, joining a cluster) | cloud-init / user data |
| Applications on Kubernetes | Kubernetes manifests, Helm, GitOps (Argo CD, Flux) |

Keep data (databases, file storage) outside the servers you replace.

## Common mistakes

- **Terraform `remote-exec` scripts** doing all the configuration.
- **Ansible creating cloud resources** that Terraform also manages, so both fight.
- **Baking secrets into images.** Fetch them at runtime.
- **Immutable servers with data on local disks**, lost at the next replacement.

## Try it

1. Your web tier runs 6 servers in an autoscaling group; a security patch is out. Describe the immutable way to apply it.
2. Why is tagging resources in Terraform important when Ansible configures them?

Possible answers: 1. Rebuild the image with Packer (which runs updates and the playbook), test it in staging, update the image ID in Terraform, and roll out with an instance refresh that replaces servers in batches; roll back by switching to the previous image. 2. Ansible's dynamic inventory uses tags to find hosts and put them in groups, so new servers are configured automatically without hard-coded addresses.

## Summary

- Terraform provisions and tags; Ansible finds hosts by tag and configures them.
- Immutable infrastructure bakes images with Packer (often running Ansible) and replaces servers; mutable updates them in place.
- Use each tool for its layer; keep secrets and data out of images.

## Key terms

- **Mutable infrastructure:** Servers updated in place over their lifetime.
- **Immutable infrastructure:** Servers never changed after creation; replaced instead.
- **Golden image:** A pre-built machine image with software and configuration included.
- **Packer:** A tool for building machine images from code.
- **Instance refresh:** Rolling replacement of instances in an autoscaling group.
