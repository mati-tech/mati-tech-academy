---
title: Building a network and servers
module: 4
position: 1
minutes: 40
objectives:
  - Provision a VPC with public and private subnets across zones
  - Control traffic with security groups
  - Launch a server with user data and connect without opening SSH
  - Estimate and clean up costs
skills: [infrastructure-as-code]
sources:
  - title: "Terraform Registry: AWS provider documentation"
    url: https://registry.terraform.io/providers/hashicorp/aws/latest/docs
  - title: "AWS documentation: VPC concepts"
    url: https://docs.aws.amazon.com/vpc/latest/userguide/how-it-works.html
  - title: "AWS documentation: Systems Manager Session Manager"
    url: https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html
---

## Why this matters

This is the classic first real IaC project: a network and a web server, built from code, reachable on the internet, then destroyed and rebuilt identically in minutes. It uses everything from modules 1–3 and the networking ideas from Cloud Fundamentals.

Use a personal or training AWS account, set a **budget alert**, and run `terraform destroy` when you finish. The resources here fit in or near the free tier except where noted.

## Credentials

Never put access keys in `.tf` files. Configure the AWS CLI (`aws configure sso` for IAM Identity Center, or a profile), and Terraform's AWS provider uses the same credentials:

```hcl
provider "aws" {
  region  = var.region
  profile = "training"            # or leave out and use AWS_PROFILE / environment credentials
  default_tags { tags = { project = "iac-course", managed_by = "terraform" } }
}
```

## The network

```hcl
data "aws_availability_zones" "available" { state = "available" }

locals {
  azs = slice(data.aws_availability_zones.available.names, 0, 2)
}

resource "aws_vpc" "main" {
  cidr_block           = "10.10.0.0/16"
  enable_dns_hostnames = true
  tags = { Name = "iac-course" }
}

resource "aws_subnet" "public" {
  for_each                = { for i, az in local.azs : az => i }
  vpc_id                  = aws_vpc.main.id
  availability_zone       = each.key
  cidr_block              = cidrsubnet(aws_vpc.main.cidr_block, 8, each.value)        # 10.10.0.0/24, 10.10.1.0/24
  map_public_ip_on_launch = true
  tags = { Name = "public-${each.key}" }
}

resource "aws_subnet" "private" {
  for_each          = { for i, az in local.azs : az => i }
  vpc_id            = aws_vpc.main.id
  availability_zone = each.key
  cidr_block        = cidrsubnet(aws_vpc.main.cidr_block, 8, each.value + 10)         # 10.10.10.0/24, 10.10.11.0/24
  tags = { Name = "private-${each.key}" }
}

resource "aws_internet_gateway" "main" {
  vpc_id = aws_vpc.main.id
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.main.id
  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.main.id
  }
}

resource "aws_route_table_association" "public" {
  for_each       = aws_subnet.public
  subnet_id      = each.value.id
  route_table_id = aws_route_table.public.id
}
```

Public subnets route to the internet gateway; private subnets have no route out. Private servers that need outbound internet (updates) require a NAT gateway, which costs money per hour, so it's left out here; in production you'd add one, or use VPC endpoints.

## Security group

```hcl
resource "aws_security_group" "web" {
  name   = "web"
  vpc_id = aws_vpc.main.id
}

resource "aws_vpc_security_group_ingress_rule" "http" {
  security_group_id = aws_security_group.web.id
  cidr_ipv4         = "0.0.0.0/0"
  from_port         = 80
  to_port           = 80
  ip_protocol       = "tcp"
}

resource "aws_vpc_security_group_egress_rule" "all" {
  security_group_id = aws_security_group.web.id
  cidr_ipv4         = "0.0.0.0/0"
  ip_protocol       = "-1"
}
```

There's no SSH rule: we'll connect with **Session Manager**, which needs no open inbound port and no SSH keys.

## The server

```hcl
data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"]
  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd-gp3/ubuntu-noble-24.04-amd64-server-*"]
  }
}

resource "aws_iam_role" "web" {
  name = "iac-course-web"
  assume_role_policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Action = "sts:AssumeRole", Principal = { Service = "ec2.amazonaws.com" } }]
  })
}

resource "aws_iam_role_policy_attachment" "ssm" {
  role       = aws_iam_role.web.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
}

resource "aws_iam_instance_profile" "web" {
  name = "iac-course-web"
  role = aws_iam_role.web.name
}

resource "aws_instance" "web" {
  ami                    = data.aws_ami.ubuntu.id
  instance_type          = "t3.micro"
  subnet_id              = aws_subnet.public[local.azs[0]].id
  vpc_security_group_ids = [aws_security_group.web.id]
  iam_instance_profile   = aws_iam_instance_profile.web.name

  metadata_options {
    http_tokens = "required"                # IMDSv2 only
  }

  user_data = templatefile("${path.module}/init.sh.tftpl", { site_name = "IaC course" })
  user_data_replace_on_change = true

  lifecycle { ignore_changes = [ami] }
  tags = { Name = "iac-course-web" }
}

output "web_url"     { value = "http://${aws_instance.web.public_dns}" }
output "instance_id" { value = aws_instance.web.id }
```

```bash
#!/bin/bash
# init.sh.tftpl: runs once at first boot
apt-get update -y
apt-get install -y nginx
echo "<h1>${site_name}</h1><p>Served by $(hostname)</p>" > /var/www/html/index.html
systemctl enable --now nginx
```

In a template file, `${site_name}` is filled in by Terraform. (To write a literal `${...}` for the shell, escape it as `$${...}`; `$(hostname)` doesn't need escaping.)

Apply, wait a minute for boot, then open the `web_url` output. Connect to the server with `aws ssm start-session --target <instance_id>` (the Session Manager plugin for the AWS CLI is needed).

## Costs and clean-up

Check what you've created with `terraform state list`. Main costs here: the instance (free tier eligible for new accounts in many regions), the public IPv4 address (AWS charges per hour for public IPv4), and data transfer. When done: `terraform destroy` and confirm in the console that nothing is left. Add a NAT gateway or load balancer only when you need them; both cost money every hour.

## Common mistakes

- **Opening SSH (port 22) to `0.0.0.0/0`.** Use Session Manager, or restrict to your IP.
- **Access keys in code or in `provider` blocks.**
- **Forgetting `destroy`** and receiving a bill.
- **Putting databases in public subnets.**

## Try it

1. How would you add a third availability zone?
2. The page doesn't load. Name three things to check.

Possible answers: 1. Change `slice(..., 0, 2)` to `0, 3` (if the region has 3 zones); `for_each` and `cidrsubnet` create the new subnets and associations automatically. 2. Whether user data ran (`/var/log/cloud-init-output.log` via Session Manager), whether the security group allows port 80 and the subnet routes to the internet gateway, and whether the instance has a public IP and you're using `http://` not `https://`.

## Summary

- Build networks with VPC, subnets per zone, an internet gateway and route tables; use `for_each` and `cidrsubnet` to scale.
- Security groups allow only what's needed; Session Manager replaces open SSH.
- User data templates configure servers at first boot; IAM roles give permissions without keys.
- Watch costs and destroy training environments.

## Key terms

- **VPC:** An isolated virtual network in the cloud.
- **Public / private subnet:** A subnet with / without a route to the internet gateway.
- **Security group:** A stateful firewall attached to resources.
- **User data:** A script or configuration run at an instance's first boot.
- **Instance profile:** Attaches an IAM role to an EC2 instance.
- **Session Manager:** AWS service for shell access without open inbound ports.
