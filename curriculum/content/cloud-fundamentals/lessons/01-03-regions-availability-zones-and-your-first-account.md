---
title: "Regions, availability zones and your first account"
module: 1
position: 3
minutes: 25
objectives:
  - Explain regions, availability zones and edge locations
  - Choose a region for latency, law, price and services
  - "Secure a new cloud account: root user, MFA and budgets"
  - Use the console and the command-line tool
skills: [cloud-concepts, cloud-operations-cost]
sources:
  - title: "AWS: Regions and Availability Zones"
    url: https://aws.amazon.com/about-aws/global-infrastructure/regions_az/
  - title: "AWS IAM: Root user best practices"
    url: https://docs.aws.amazon.com/IAM/latest/UserGuide/root-user-best-practices.html
  - title: "AWS CLI: Getting started"
    url: https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-getting-started.html
---

## Why this matters

Where your resources run affects how fast your app feels, whether it survives a data centre failure, what it costs and which laws apply. And the first hour with a new account decides a lot about its security: many compromised accounts were never protected with MFA, and many surprise bills came from accounts with no budget alert.

## The global infrastructure

- A **region** is a geographic area, such as Frankfurt (`eu-central-1` at AWS) or Northern Virginia (`us-east-1`). Regions are independent of each other; most services and data stay in the region you choose.
- An **availability zone (AZ)** is one or more separate data centres within a region, with independent power, cooling and networking, connected to the other AZs by fast links. A region usually has three or more AZs.
- **Edge locations** are smaller sites in many cities, used by CDNs and DNS (lesson 4.2) to serve users nearby.

Designing across **two or more AZs** protects you from a single data centre failure (lesson 2.3). Designing across regions protects against a regional outage, at much higher cost and complexity.

## Choosing a region

1. **Law and data residency:** where may the data be stored?
2. **Latency:** close to your users. Within a continent, round trips are typically tens of milliseconds; across the world, 150–300 ms.
3. **Services:** new services often arrive in some regions first.
4. **Price:** the same service can cost noticeably different amounts in different regions.

## Securing a new account

When you sign up, you get a **root user** (AWS) or account owner with unlimited power. Protect it immediately:

1. **Turn on MFA** for the root user (an authenticator app or, better, a hardware security key).
2. **Don't use the root user day to day.** Create a separate administrator identity (in AWS, through IAM Identity Center or an IAM user) with MFA, and use that.
3. **Never create access keys for the root user.**
4. **Set a budget with alerts** (AWS Budgets, Azure Cost Management, Google Cloud Budgets) at a small amount, such as 5 or 10 in your currency, so you hear about unexpected charges at once.
5. **Turn on the audit log** (AWS CloudTrail is on by default for 90 days of management events; lesson 5.2).

Use the **free tier or trial credits** for this course, and **delete resources** when you finish each exercise. Free-tier terms differ by provider and change over time, so read your provider's current offer.

## Console and CLI

The **web console** is good for exploring. The **command-line interface (CLI)** is better for repeatable work and scripts. With the AWS CLI installed:

```bash
aws configure sso        # recommended: log in through IAM Identity Center
aws sts get-caller-identity
aws ec2 describe-regions --query "Regions[].RegionName" --output text
```

`aws sts get-caller-identity` shows which account and identity you're using: run it whenever you're unsure. Short-lived credentials from SSO are safer than long-lived access keys stored in `~/.aws/credentials` (lesson 5.1).

Other providers have equivalents: `az` for Azure, `gcloud` for Google Cloud, `yc` for Yandex Cloud.

## Common mistakes

- **Using the root user** for everyday work.
- **No MFA** on powerful accounts.
- **No budget alert**, discovering a large bill weeks later.
- **Creating resources in the wrong region** and forgetting them; the console shows one region at a time.

## Try it

1. A company in Germany serves customers in Europe and must keep customer data in the EU. Which kind of region should it use, and how many AZs for its database?
2. List the first four things you do after creating a new cloud account.

Possible answers: 1. An EU region close to its users, such as Frankfurt, with the database replicated across at least two AZs. 2. Enable MFA on the root user; create an admin identity with MFA and stop using root; set a budget alert; check that audit logging is on.

## Summary

- Regions are independent geographic areas; AZs are isolated data centres within a region; edge locations serve content nearby.
- Choose regions for law, latency, services and price; use several AZs for resilience.
- Lock down the root user with MFA, use a separate admin identity, set budgets, and keep audit logs.
- Use the CLI for repeatable work and check your identity with `get-caller-identity`.

## Key terms

- **Region:** A geographic area containing several availability zones.
- **Availability zone:** An isolated data centre (or group) within a region.
- **Edge location:** A site close to users used for caching and DNS.
- **Root user:** The all-powerful owner identity of a cloud account.
- **Budget alert:** A notification when spending passes a threshold.
