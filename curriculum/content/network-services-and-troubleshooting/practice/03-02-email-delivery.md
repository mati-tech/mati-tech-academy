---
title: Audit email authentication for a domain
kind: homework
submit: text
points: 15
minutes: 150
---

## Task

Audit the email setup of a domain you control or have permission to examine (your organisation, a club, a family business; or a lab domain).

1. Retrieve and explain its MX, SPF, DKIM (find at least one selector from a received message's headers), DMARC and PTR records with `dig`.
2. Send a test message to a mailbox at a large provider and analyse the received headers: Authentication-Results, alignment, the Received path and delays.
3. List every service that sends email as the domain (newsletters, CRM, ticketing) and check whether each is aligned.
4. Write a DMARC rollout plan from the current state to `p=reject`, including report monitoring and fixes for unaligned senders.

## What to hand in

A text answer with the records, header analysis, sender list and rollout plan.

## How it's graded

| Criterion | Points |
| --- | --- |
| Records retrieved and explained | 4 |
| Header analysis | 4 |
| Sender inventory with alignment | 3 |
| Realistic rollout plan | 4 |
