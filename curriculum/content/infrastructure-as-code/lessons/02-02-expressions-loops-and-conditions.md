---
title: Expressions, loops and conditions
module: 2
position: 2
minutes: 35
objectives:
  - Create many similar resources with count and for_each
  - Transform collections with for expressions and built-in functions
  - Make parts of a configuration conditional
  - Generate nested blocks with dynamic blocks
skills: [infrastructure-as-code]
sources:
  - title: "Terraform documentation: The for_each meta-argument"
    url: https://developer.hashicorp.com/terraform/language/meta-arguments/for_each
  - title: "Terraform documentation: For expressions"
    url: https://developer.hashicorp.com/terraform/language/expressions/for
  - title: "Terraform documentation: Built-in functions"
    url: https://developer.hashicorp.com/terraform/language/functions
---

## Why this matters

Real infrastructure has repetition: five users, three subnets, a DNS record per service, a firewall rule per allowed network. Loops and conditions let one block describe all of them from data, so adding a user means adding one line, not copying a resource.

## count

`count` creates N copies; each has `count.index` (0, 1, 2…):

```hcl
resource "aws_instance" "worker" {
  count         = var.worker_count
  ami           = var.ami_id
  instance_type = "t3.small"
  tags = { Name = "worker-${count.index}" }
}
# refer to them as aws_instance.worker[0], or all IDs: aws_instance.worker[*].id
```

The catch: resources are identified by **position**. With `count` over a list `["alice", "bob", "carol"]`, removing `"alice"` shifts bob to index 0 and carol to 1, so Terraform **changes or replaces** bob and carol and destroys index 2. Use `count` for identical copies or on/off switches, not for lists of distinct things.

## for_each

`for_each` takes a **map** or **set of strings**; each instance is identified by its **key**:

```hcl
variable "users" {
  type = map(object({ team = string }))
  default = {
    alice = { team = "platform" }
    bob   = { team = "data" }
    carol = { team = "platform" }
  }
}

resource "aws_iam_user" "this" {
  for_each = var.users
  name     = each.key
  tags     = { team = each.value.team }
}
# aws_iam_user.this["bob"]
```

Removing alice now removes only `aws_iam_user.this["alice"]`. **Prefer `for_each`** for collections of distinct things. Keys must be known before apply (not values computed by other resources).

## for expressions

Transform collections, like list comprehensions in Python:

```hcl
locals {
  upper_names   = [for name in keys(var.users) : upper(name)]               # ["ALICE", "BOB", "CAROL"]
  platform_team = [for name, u in var.users : name if u.team == "platform"]  # ["alice", "carol"]
  user_arns     = { for name, user in aws_iam_user.this : name => user.arn }  # map name -> ARN
}
```

Square brackets produce a list, curly braces a map (`key => value`).

## Useful functions

| Function | Example | Result |
| --- | --- | --- |
| `merge` | `merge({a=1}, {b=2})` | `{a=1, b=2}` |
| `lookup` | `lookup(var.sizes, var.env, "t3.micro")` | value or default |
| `toset` | `toset(["a", "b", "a"])` | `["a", "b"]` (unique) |
| `cidrsubnet` | `cidrsubnet("10.0.0.0/16", 8, 2)` | `"10.0.2.0/24"` |
| `format` | `format("web-%02d", 3)` | `"web-03"` |
| `join` / `split` | `join(",", ["a", "b"])` | `"a,b"` |
| `file` / `templatefile` | `templatefile("init.sh.tftpl", { port = 80 })` | file contents with variables filled in |
| `try` | `try(var.config.port, 8080)` | value, or fallback if missing |

Try them interactively with `terraform console`.

## Conditions

The conditional expression is `condition ? true_value : false_value`:

```hcl
locals {
  instance_type = var.environment == "prod" ? "t3.medium" : "t3.micro"
}

# create a resource only in production
resource "aws_cloudwatch_metric_alarm" "cpu_high" {
  count = var.environment == "prod" ? 1 : 0
  # ...
}

# with for_each, use an empty map to create nothing
resource "aws_route53_record" "extra" {
  for_each = var.create_dns ? var.records : {}
  # ...
}
```

Refer to a conditional resource carefully: `one(aws_cloudwatch_metric_alarm.cpu_high[*].arn)` returns the ARN or `null`.

## dynamic blocks

Some resources have repeated nested blocks, such as rules in a security group. `dynamic` generates them:

```hcl
variable "ingress_ports" {
  type    = list(number)
  default = [80, 443]
}

resource "aws_security_group" "web" {
  name   = "web"
  vpc_id = var.vpc_id

  dynamic "ingress" {
    for_each = var.ingress_ports
    content {
      from_port   = ingress.value
      to_port     = ingress.value
      protocol    = "tcp"
      cidr_blocks = ["0.0.0.0/0"]
    }
  }
}
```

Use dynamic blocks sparingly: heavily generated code is hard to read.

## Common mistakes

- **`count` over a list of distinct items**, causing surprise replacements when the list changes.
- **`for_each` over values only known after apply** ("Invalid for_each argument").
- **Clever one-line expressions** nobody can review. Readable beats short.
- **Converting a resource from `count` to `for_each`** without `moved` blocks (lesson 4.3), which destroys and re-creates it.

## Try it

1. Write a `for` expression that turns `["web", "api"]` into a map `{ web = "web.example.com", api = "api.example.com" }`.
2. You manage DNS records with `count` over `["a", "b", "c"]` and remove `"a"`. What does the plan do, and how would `for_each` behave?

Possible answers: 1. `{ for name in ["web", "api"] : name => "${name}.example.com" }`. 2. With `count`, index 0 becomes "b" and 1 becomes "c", so both are updated or replaced and index 2 is destroyed. With `for_each = toset([...])`, only the record with key "a" is destroyed.

## Summary

- `count` makes N copies by index; `for_each` makes one per key and is better for distinct items.
- `for` expressions and built-in functions transform data; test them in `terraform console`.
- Conditions use `? :`, and `count = cond ? 1 : 0` or an empty map makes resources optional.
- `dynamic` generates nested blocks; keep it readable.

## Key terms

- **count / for_each:** Meta-arguments that create multiple instances of a resource.
- **each.key / each.value:** The current key and value inside `for_each`.
- **for expression:** Builds a list or map from another collection.
- **dynamic block:** Generates repeated nested blocks.
- **terraform console:** An interactive shell for evaluating expressions.
