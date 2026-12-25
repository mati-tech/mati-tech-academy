---
title: Data protection and key management
module: 3
position: 1
minutes: 40
objectives:
  - Classify data and choose protections
  - Design envelope encryption and key hierarchies
  - Manage keys and secrets at scale
skills: [identity-data-protection-architecture]
sources:
  - title: "NIST SP 800-57 Part 1 Rev. 5: Recommendation for key management"
    url: https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final
  - title: "Google Cloud: Envelope encryption"
    url: https://cloud.google.com/kms/docs/envelope-encryption
  - title: "cryptography: AEAD (AES-GCM) reference"
    url: https://cryptography.io/en/latest/hazmat/primitives/aead/
---

## Why this matters

Encryption is only as strong as key management. Many "encrypted" databases were breached because the keys sat next to the data, the application had permission to decrypt everything, or keys were never rotated. Architects decide what data needs which protection, how keys are organised and who can use them, so that a stolen disk, a leaked backup or even a compromised service exposes as little as possible.

## Classify first

A simple scheme (public, internal, confidential, restricted) tied to handling rules:

| Class | Examples | Protections |
|---|---|---|
| Public | Marketing pages | Integrity (no defacement) |
| Internal | Policies, internal wiki | Access limited to staff |
| Confidential | Customer records, contracts | Encryption at rest and in transit, role-based access, logging |
| Restricted | Card data, health records, passport scans, keys | Field-level encryption or tokenisation, strict access, separate keys, masking, extra monitoring |

Data protection laws (GDPR, 152-FZ special categories such as health data) and standards (PCI DSS) map directly onto these classes.

## Layers of encryption

- **In transit**: TLS 1.2+ everywhere, including inside the data centre (mTLS between services).
- **At rest**: disk, volume or storage-service encryption protects against stolen hardware and some backup leaks, but not against an attacker using the application's access.
- **Application- or field-level**: the application encrypts sensitive fields before storing them, with keys the database never sees; protects even from database admins and SQL injection that dumps tables.
- **Tokenisation**: replace values (card numbers) with tokens; real values stored in a separate, tightly controlled vault.

## Envelope encryption

Keys are organised in a hierarchy: a **key encryption key (KEK)** kept in a key management service or HSM never leaves it; it encrypts **data encryption keys (DEKs)**, which encrypt the data. Store the wrapped DEK next to the data:

```python
import os, json, base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag

class ToyKMS:
    """Stands in for a cloud KMS or HSM: the KEK never leaves this object, and every use is logged."""
    def __init__(self):
        self._keys = {"kek-customers-v1": AESGCM.generate_key(bit_length=256)}
        self.audit = []
    def wrap(self, key_id, dek, caller):
        self.audit.append(("wrap", key_id, caller)); n = os.urandom(12)
        return n + AESGCM(self._keys[key_id]).encrypt(n, dek, key_id.encode())
    def unwrap(self, key_id, blob, caller, allowed=("orders-service",)):
        self.audit.append(("unwrap", key_id, caller))
        if caller not in allowed:
            raise PermissionError(f"{caller} may not use {key_id}")
        return AESGCM(self._keys[key_id]).decrypt(blob[:12], blob[12:], key_id.encode())

kms = ToyKMS()

def encrypt_record(record, customer_id):
    dek = AESGCM.generate_key(bit_length=256)                      # one DEK per record (or per tenant)
    nonce = os.urandom(12)
    ct = AESGCM(dek).encrypt(nonce, json.dumps(record).encode(), customer_id.encode())   # customer id bound as associated data
    return {"key_id": "kek-customers-v1", "wrapped_dek": kms.wrap("kek-customers-v1", dek, "orders-service"),
            "nonce": nonce, "ciphertext": ct}

def decrypt_record(stored, customer_id, caller):
    dek = kms.unwrap(stored["key_id"], stored["wrapped_dek"], caller)
    return json.loads(AESGCM(dek).decrypt(stored["nonce"], stored["ciphertext"], customer_id.encode()))

row = encrypt_record({"name": "Olga Ivanova", "passport": "4510 123456", "phone": "+7 900 000-00-00"}, "C-1001")
print("stored ciphertext (first bytes):", base64.b64encode(row["ciphertext"][:24]).decode(), "...")
print("decrypted by orders-service:", decrypt_record(row, "C-1001", "orders-service")["name"])
try:
    decrypt_record(row, "C-1001", "reporting-job")
except PermissionError as e:
    print("reporting-job:", e)
try:
    decrypt_record(row, "C-2002", "orders-service")                 # ciphertext moved to another customer's row
except InvalidTag:
    print("swapped into another customer's record: decryption fails (associated data mismatch)")
print("KMS audit log:", kms.audit)
```

```text
stored ciphertext (first bytes): BmPjy+1HPT+l59hFNimPABkcZQt0IJuO ...
decrypted by orders-service: Olga Ivanova
reporting-job: reporting-job may not use kek-customers-v1
swapped into another customer's record: decryption fails (associated data mismatch)
KMS audit log: [('wrap', 'kek-customers-v1', 'orders-service'), ('unwrap', 'kek-customers-v1', 'orders-service'), ('unwrap', 'kek-customers-v1', 'reporting-job'), ('unwrap', 'kek-customers-v1', 'orders-service')]
```

Benefits: the KEK stays in the KMS/HSM; each use is authorised and logged; rotating the KEK means re-wrapping small DEKs rather than re-encrypting all data; deleting a DEK makes its data unrecoverable (**crypto-shredding**, useful for deletion requests). Binding context as associated data stops ciphertexts being swapped between records. (The passport number above is invented.)

## Key management at scale

- Use a managed **KMS** or **HSM** (cloud KMS, HashiCorp Vault, on-premises HSMs; in Russia, certified cryptographic tools using GOST algorithms are required for some regulated systems).
- **Separate keys** by environment, data class and tenant; separate duties (key admins can't read data; data admins can't manage keys).
- **Rotation** schedules and procedures; automatic where possible.
- **Access policies** per key, least privilege, logged and monitored.
- **Backup and recovery** of keys (losing a key means losing the data), with strict controls.
- **Secrets** (API keys, database passwords) in a secrets manager with dynamic, short-lived credentials where possible; never in code, images or plain environment variables.

## Common mistakes

- **Keys stored with the data** (or in the same config file).
- **One key for everything**, forever.
- **Relying only on disk encryption** against application-level attacks.
- **Custom cryptography** or deprecated algorithms (DES, MD5, ECB mode).
- **No key recovery plan.**

## Try it

A SaaS company stores customers' uploaded contracts in object storage and wants each customer to be able to revoke the company's ability to read their data. Design the encryption.

Possible answer: per-tenant envelope encryption: each document encrypted with its own DEK; DEKs wrapped by a per-tenant KEK; offer **customer-managed keys** (BYOK/HYOK) where the tenant's KEK lives in their own KMS account and the SaaS is granted permission to use it; revoking that permission makes all their documents unreadable (crypto-shredding by the customer). Add access logs the customer can see, caching of unwrapped DEKs only briefly in memory, and a documented recovery process for the tenant's key.

## Summary

- Classify data and map classes to protections; combine encryption in transit, at rest, at field level and tokenisation as needed.
- Use envelope encryption: KEKs in a KMS/HSM wrap per-record or per-tenant DEKs; bind context as associated data; crypto-shred by deleting keys.
- Manage keys and secrets centrally with separation, least privilege, rotation, logging and recovery; never store keys or secrets with code or data.

## Key terms

- **Data classification:** Labelling data by sensitivity with handling rules.
- **Envelope encryption:** Encrypting data with DEKs, which are encrypted by KEKs.
- **KMS / HSM:** Key management service / hardware security module.
- **Tokenisation:** Replacing sensitive values with tokens.
- **Crypto-shredding:** Making data unrecoverable by destroying its keys.
- **AEAD:** Authenticated encryption with associated data (for example AES-GCM).
