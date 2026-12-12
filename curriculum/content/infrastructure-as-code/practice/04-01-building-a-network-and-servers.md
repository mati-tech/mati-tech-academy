---
title: A web server from code
kind: homework
submit: [link, text]
points: 25
minutes: 180
---

## Task

In a cloud account with a budget alert (AWS in the lesson; Azure or Google Cloud equivalents are fine):

1. Write Terraform that creates a network with public and private subnets in two zones, a security group allowing only HTTP (and HTTPS if you add a certificate), and one web server built from a looked-up image that installs a web server through a user-data template showing the server's name and the environment.
2. Use no SSH: connect with Session Manager (or the provider's equivalent) and show `systemctl status` for the web server.
3. Output the URL and open it.
4. Run Checkov or Trivy on the configuration; fix at least two findings and justify any you accept with an in-code comment.
5. Destroy everything and rebuild it from scratch; time how long the rebuild takes.
6. Destroy again and confirm in the console that nothing is left.

## What to hand in

A link to your repository (no state or secrets) and a text answer with: a screenshot or `curl` output of the page, the Session Manager evidence, the scanner results before and after, the rebuild time, and a short note on the estimated monthly cost if it had kept running.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct network across two zones using for_each/cidrsubnet | 6 |
| Least-privilege security group and no open SSH | 4 |
| Server configured by a user-data template; URL output works | 5 |
| Scanner findings fixed or justified | 4 |
| Destroy and rebuild demonstrated; costs considered | 6 |
