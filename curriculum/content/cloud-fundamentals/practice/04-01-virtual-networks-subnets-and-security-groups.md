---
title: Design a secure cloud network
kind: homework
submit: text
points: 15
minutes: 75
---

## Task

Design (on paper or a diagramming tool; building it is optional) the network for a three-tier application: a public web front end, an API tier and a PostgreSQL database, in two availability zones. The company's office network uses `10.0.0.0/16` and it plans to connect it later with a site-to-site VPN.

1. Choose a VPC CIDR and six subnets (public, app and data tiers in two AZs). Explain why your range won't conflict with the office.
2. Write the route table for each subnet type.
3. Write the security groups with inbound rules (port, source) for the load balancer, the API and the database.
4. Explain how administrators get shell access to API servers, and how API servers download updates and reach object storage.
5. List what you would log (flow logs, load balancer logs) and why.

## What to hand in

A diagram plus your tables and answers.

## How it's graded

| Criterion | Points |
| --- | --- |
| Non-overlapping CIDR and correct subnets in two AZs | 3 |
| Correct route tables (internet gateway, NAT/endpoints) | 3 |
| Least-privilege security groups referencing each other | 4 |
| Secure admin and outbound access | 3 |
| Sensible logging | 2 |
