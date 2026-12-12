---
title: Encryption and key management
module: 3
position: 1
minutes: 30
objectives:
  - Choose key ownership models from provider-managed to external keys
  - Write key policies that separate key administration from key use
  - Plan rotation, deletion protection and auditing of keys
  - Encrypt data in transit and at the application level where needed
skills: [cloud-security-posture]
sources:
  - title: "AWS KMS: Key policies"
    url: https://docs.aws.amazon.com/kms/latest/developerguide/key-policies.html
  - title: "Azure Key Vault: About keys"
    url: https://learn.microsoft.com/en-us/azure/key-vault/keys/about-keys
  - title: "Google Cloud KMS: Customer-managed encryption keys"
    url: https://cloud.google.com/kms/docs/cmek
---

## Why this matters

Encryption is everywhere in the cloud, often switched on by default, so "is it encrypted?" is rarely the real question. The real questions are **who controls the keys**, **who can use them**, and **what happens if they're deleted or misused**. Key management decides whether encryption actually protects you from an insider, a compromised role or a legal demand, or is just a checkbox.

## Key ownership models

| Model | Who controls | Typical use |
| --- | --- | --- |
| **Provider-managed keys** | Provider fully | Default; protects against physical disk theft |
| **Customer-managed keys (CMK)** in KMS / Key Vault / Cloud KMS | You control policy, rotation, disabling; provider runs the HSMs | Sensitive data, compliance, separation of duties |
| **Customer-supplied / imported key material** | You generate the key; provider stores it | Regulations requiring your own key generation |
| **External key managers / dedicated HSMs** (AWS XKS, CloudHSM, Azure Managed HSM, Google EKM) | Keys stay in your HSM, outside the provider | Sovereignty, strict regulators; highest effort and availability risk |

## How services use keys: envelope encryption

Services don't send your data to KMS. They ask KMS for a **data key**, encrypt the data locally with it, and store the data key **encrypted** by your KMS key next to the data. To decrypt, the service asks KMS to decrypt the data key, which requires permission on your key, and every such call is **logged** (CloudTrail, Key Vault logs). So a key policy controls who can read the data, and logs show every use.

## Key policies and separation of duties

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "KeyAdministratorsCannotUseKey",
      "Effect": "Allow",
      "Principal": { "AWS": "arn:aws:iam::111122223333:role/kms-admins" },
      "Action": ["kms:Describe*", "kms:Put*", "kms:Enable*", "kms:Disable*", "kms:TagResource", "kms:ScheduleKeyDeletion", "kms:CancelKeyDeletion"],
      "Resource": "*"
    },
    {
      "Sid": "AppCanEncryptDecryptViaRDSOnly",
      "Effect": "Allow",
      "Principal": { "AWS": "arn:aws:iam::111122223333:role/shop-api" },
      "Action": ["kms:Decrypt", "kms:GenerateDataKey*"],
      "Resource": "*",
      "Condition": { "StringEquals": { "kms:ViaService": "rds.eu-central-1.amazonaws.com" } }
    }
  ]
}
```

- **Administrators** manage the key but can't decrypt data; **users** (applications) can use it but can't change it.
- Conditions such as `kms:ViaService` restrict use to a specific service.
- Separate keys per **environment** and **data class**, so a compromise is contained.

(A real key policy also needs a statement letting the account's IAM manage access, or a carefully designed alternative; never lock yourself out.)

## Rotation, deletion and availability

- Enable **automatic rotation** (annually or more often); old key versions remain for decryption.
- **Deletion is destructive:** data encrypted with a deleted key is lost. KMS enforces a waiting period (7–30 days); alert on `ScheduleKeyDeletion` and protect key deletion with SCPs. Attackers may try "ransomware via key deletion" or encrypting data with their own external key.
- Multi-region keys or replicated keys for DR, so backups in the DR region can be decrypted.
- With external keys, **your** HSM's availability becomes the service's availability.

## In transit and in the application

- **TLS 1.2+ everywhere**, including between services and to databases; enforce with policies (`aws:SecureTransport`, database parameters requiring SSL). Use managed certificates (ACM, Key Vault certificates, Certificate Manager) with automatic renewal.
- **Mutual TLS** between services where identity matters (service meshes).
- **Application-level (field) encryption** for the most sensitive values (national ID numbers, health data): encrypt with a data key before storing, so database admins, backups and analytics never see plaintext. Libraries: AWS Encryption SDK, Tink.
- **Tokenisation** for payment card numbers: replace the number with a token; only a vault service can map back.

## Common mistakes

- **One key for everything**, with broad use permissions.
- **Key administrators who can also decrypt** all data.
- **No alerting on key deletion or policy changes.**
- **Assuming "encrypted at rest" protects against a compromised role** that has decrypt permission.

## Try it

1. Your auditor asks how you ensure database administrators can't read customers' national ID numbers. Propose a design.
2. Why is deleting a KMS key dangerous, and how do you protect against it?

Possible answers: 1. Encrypt the national ID field in the application with a data key from a dedicated KMS key whose policy allows decrypt only to the application role (not DBAs); DBAs manage the database but see only ciphertext; access to decrypt is logged and alerted; consider tokenisation for lookups. 2. All data encrypted with that key becomes permanently unreadable (including backups). Protect with an SCP denying `kms:ScheduleKeyDeletion` except for a break-glass role, alerts on deletion scheduling, the mandatory waiting period, and limited key administrators.

## Summary

- The key question is who controls and can use keys: provider-managed, customer-managed, imported or external.
- Envelope encryption means key permissions control data access and every use is logged.
- Separate key administration from use, use conditions, and separate keys per environment and data class.
- Rotate automatically, protect against deletion, plan keys for DR; enforce TLS; encrypt the most sensitive fields in the application.

## Key terms

- **KMS:** Key management service.
- **Customer-managed key:** An encryption key whose policy and lifecycle you control.
- **Envelope encryption:** Encrypting data with data keys protected by a master key.
- **HSM:** Hardware security module for protecting keys.
- **Key rotation:** Replacing key material periodically.
- **Tokenisation:** Replacing sensitive values with non-sensitive tokens.
