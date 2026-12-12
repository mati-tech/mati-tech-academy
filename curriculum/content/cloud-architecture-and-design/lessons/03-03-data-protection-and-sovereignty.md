---
title: Data protection and sovereignty
module: 3
position: 3
minutes: 25
objectives:
  - Design encryption with managed keys across services
  - Meet data residency, sovereignty and retention requirements
  - Classify data and apply controls proportional to sensitivity
skills: [cloud-solution-architecture]
sources:
  - title: "AWS Key Management Service concepts"
    url: https://docs.aws.amazon.com/kms/latest/developerguide/concepts.html
  - title: "European Data Protection Board: International transfers"
    url: https://www.edpb.europa.eu/sme-data-protection-guide/international-data-transfers_en
  - title: "Microsoft: Sovereign cloud"
    url: https://www.microsoft.com/en-us/industry/sovereignty/cloud
---

## Why this matters

Customers, regulators and governments increasingly ask: where is our data, who can read it, and can it be deleted? A hospital's records, a bank's transactions or citizens' identity data may legally have to stay in a country, be encrypted with keys the organisation controls, and be kept or deleted on schedule. These requirements shape the architecture from the start: region choice, key management, logging and even which services you can use.

## Classify the data

Not all data needs the same protection. A simple scheme:

| Class | Examples | Typical controls |
| --- | --- | --- |
| Public | Course catalogue, marketing pages | Integrity, availability |
| Internal | Internal docs, metrics | Access limited to staff |
| Confidential | Customer contact details, contracts | Encryption, least privilege, audit logs |
| Restricted | Health records, national ID numbers, payment card data | All of the above plus strong key control, masking, strict residency, extra monitoring, minimal copies |

Tag resources with their classification so policies, monitoring and costs can follow it. Tools like Amazon Macie, Microsoft Purview and Google Sensitive Data Protection discover sensitive data in storage.

## Encryption and keys

- **In transit:** TLS everywhere, including between internal services and to databases (enforce it).
- **At rest:** enabled by default on most managed services. The choice is **who controls the key**:
  - Provider-managed keys: simplest.
  - **Customer-managed keys** in KMS / Key Vault / Cloud KMS: you control rotation, access policies and can disable the key (making data unreadable), with every use logged.
  - **External keys / HSMs** (CloudHSM, Managed HSM, External Key Manager, "hold your own key"): for the strictest requirements.
- **Envelope encryption:** data is encrypted with data keys, which are encrypted by a master key in KMS; services do this for you.
- Separate keys per environment and data class; restrict who can use and administer keys (key administrators shouldn't automatically read data).
- **Application-level encryption** for the most sensitive fields (encrypt national ID numbers before storing), so database administrators and backups never see plaintext.

## Residency and sovereignty

- **Data residency:** data must be stored in a particular country or region (for example Russia's personal data localisation law requires citizens' personal data to be initially stored in Russia; the EU's GDPR restricts transfers outside the EEA without safeguards).
- **Sovereignty:** control and legal jurisdiction over data and operations, including who can be compelled to provide access.

Architecture implications:

- Choose **regions** accordingly and enforce them with guardrails (deny other regions, lesson 1.2).
- Check where **global services** store data (logs, CDNs caches, support tickets, backups, analytics, AI services) and configure them.
- Keep **DR copies** in an allowed second region (sometimes in the same country, which limits options).
- Some governments require local or "sovereign cloud" providers or dedicated offerings (sovereign regions, local partner-operated clouds, on-premises extensions like AWS Outposts, Azure Local, Google Distributed Cloud).

## Retention and deletion

- Define **retention** per data type (legal minimums and maximums): financial records may need 5–10 years; logs perhaps 1 year; marketing data only with consent.
- Implement it: lifecycle rules, database TTLs, partition drops, backup retention matching the policy.
- Support **deletion requests** across primary stores, derived stores, analytics and backups (deleted as backups expire, documented).
- Use **legal holds** when litigation requires data to be kept.

## Common mistakes

- **Treating all data the same**, either over-engineering everything or under-protecting the sensitive parts.
- **Residency violated by "global" services** (logs, support, AI APIs) nobody checked.
- **Key administrators who can also read all data.**
- **Keeping everything forever** "just in case".

## Try it

1. A health app must keep patient data in one country and let the hospital revoke the provider's ability to read it. What do you design?
2. Which hidden places might copy personal data out of the approved region?

Possible answers: 1. Deploy all data stores and backups in in-country region(s) (two if available for DR) with region-deny guardrails; encrypt with customer-managed keys (or external/HSM keys held by the hospital) whose policy the hospital controls, so disabling them makes data unreadable; application-level encryption for the most sensitive fields; audit all key usage. 2. Centralised logging and monitoring services, CDN caches, cross-region backups or DR replicas, analytics/data warehouses, support cases with attachments, email and SMS providers, error-tracking SaaS, and AI/ML APIs processing text.

## Summary

- Classify data and apply controls in proportion to sensitivity; tag resources.
- Encrypt in transit and at rest; choose key control (provider, customer-managed, external/HSM); separate key administration from data access; encrypt the most sensitive fields in the application.
- Design regions and services for residency and sovereignty and enforce them with guardrails.
- Implement retention and deletion everywhere data lives.

## Key terms

- **Data classification:** Labelling data by sensitivity.
- **Customer-managed key:** An encryption key you control in a key management service.
- **Envelope encryption:** Encrypting data keys with a master key.
- **Data residency:** Requirements on the location of data storage.
- **Data sovereignty:** Legal control and jurisdiction over data.
- **Legal hold:** Preserving data despite normal retention rules.
