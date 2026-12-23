---
title: Cryptography for developers
module: 4
position: 1
minutes: 35
objectives:
  - Choose standard algorithms and libraries
  - Use authenticated encryption correctly
  - Avoid common crypto mistakes
skills: [secure-coding-practices]
sources:
  - title: "OWASP Cryptographic Storage Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html
  - title: "pyca/cryptography documentation"
    url: https://cryptography.io/
  - title: "Mozilla server-side TLS guidelines"
    url: https://wiki.mozilla.org/Security/Server_Side_TLS
---

## Why this matters

Cryptographic failures are number two in the OWASP Top 10, and they're rarely broken algorithms: they're developers using good algorithms wrongly (reused nonces, unauthenticated encryption, keys in code) or choosing the wrong tool (encrypting passwords instead of hashing them). The rule is simple: **don't invent cryptography**, use well-reviewed libraries with safe defaults, and know which tool fits which job.

## Which tool for which job?

| Goal | Use | Not |
|---|---|---|
| Store passwords | Argon2id, scrypt, bcrypt (lesson 3.1) | Encryption, SHA-256 |
| Protect data in transit | TLS 1.2+ (prefer 1.3) with valid certificates | Custom protocols |
| Encrypt data at rest | Authenticated encryption: AES-GCM, ChaCha20-Poly1305 (or a KMS envelope) | AES-ECB, AES-CBC without a MAC |
| Check integrity with a shared key | HMAC-SHA-256 | Plain hash of secret + data |
| Sign data (public verification) | Ed25519, ECDSA P-256, RSA-PSS 3072+ | RSA PKCS#1 v1.5 for new designs |
| Random tokens and keys | OS cryptographic RNG (`secrets`, `os.urandom`, `SecureRandom`) | `random`, `Math.random()` |
| Fingerprints, deduplication | SHA-256, BLAKE2/3 | MD5, SHA-1 (collisions) |

Regional requirements may apply: Russian GOST algorithms (Kuznyechik, Streebog, GOST R 34.10) for certified systems, or FIPS 140-validated modules in US government work.

## Authenticated encryption in practice

```python
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag

key = AESGCM.generate_key(bit_length=256)          # in production: from a KMS or secret store
aead = AESGCM(key)

def encrypt(plaintext: bytes, record_id: str) -> bytes:
    nonce = os.urandom(12)                           # unique per encryption with this key
    return nonce + aead.encrypt(nonce, plaintext, record_id.encode())   # record_id as associated data

def decrypt(blob: bytes, record_id: str) -> bytes:
    return aead.decrypt(blob[:12], blob[12:], record_id.encode())

blob = encrypt(b"diagnosis: J06.9", "patient:1001")
print("ciphertext length:", len(blob), "| decrypts:", decrypt(blob, "patient:1001"))

tampered = bytearray(blob); tampered[20] ^= 0x01
for label, data, rid in [("tampered byte", bytes(tampered), "patient:1001"), ("moved to another record", blob, "patient:2002")]:
    try: decrypt(data, rid)
    except InvalidTag: print(f"{label}: rejected (authentication failed)")

# Why ECB is dangerous: equal plaintext blocks give equal ciphertext blocks
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
ecb = Cipher(algorithms.AES(key), modes.ECB()).encryptor()
ct = ecb.update(b"PAID-1000-ROUBLE" * 3) + ecb.finalize()
print("ECB blocks identical:", ct[0:16] == ct[16:32] == ct[32:48])
```

```text
ciphertext length: 44 | decrypts: b'diagnosis: J06.9'
tampered byte: rejected (authentication failed)
moved to another record: rejected (authentication failed)
ECB blocks identical: True
```

- **Authenticated** encryption detects any modification (the tampered byte) and, with **associated data**, binds the ciphertext to its context so it can't be copied to another record.
- The **nonce** must never repeat with the same key; with AES-GCM, a repeated nonce can expose the authentication key and plaintext relationships. Random 96-bit nonces are fine up to roughly 2³² encryptions per key; rotate keys before that, or use XChaCha20-Poly1305 or AES-GCM-SIV for extra margin.
- **ECB** leaks patterns; never use it.
- Prefer high-level APIs (Fernet in Python's `cryptography`, libsodium's `secretbox`, Google Tink) that choose parameters for you.

## Key management

The hard part of encryption is protecting **keys**:

- Keep keys out of code and repositories (lesson 4.2); use a **KMS** (AWS KMS, Google Cloud KMS, Yandex KMS, HashiCorp Vault Transit) or an HSM.
- **Envelope encryption**: data encrypted with a data key, which is itself encrypted by a master key in the KMS; rotating the master key doesn't require re-encrypting all data.
- **Separate keys** by purpose and environment; rotate on schedule and on suspicion.
- Limit who and what can decrypt, and log key use.

## TLS

Use TLS 1.2 or 1.3 everywhere (including internal services), redirect HTTP to HTTPS, set **HSTS** (`Strict-Transport-Security: max-age=31536000; includeSubDomains`), automate certificates (Let's Encrypt/ACME), and **never disable certificate verification** in clients (`verify=False`), even "temporarily". Follow Mozilla's TLS configuration guidelines.

## Common mistakes

- **Homemade algorithms** or "encryption" with XOR or base64.
- **Unauthenticated modes** (CBC without MAC, CTR alone) and **ECB**.
- **Nonce or IV reuse**, hard-coded IVs.
- **Keys in source code**, config files in Git, or the same key everywhere.
- **`random` for tokens**; MD5/SHA-1 for security purposes; disabled TLS verification.

## Try it

A team plans to store customers' passport scans in object storage. Design the cryptography.

Possible answer: TLS 1.2+ for uploads and downloads; server-side envelope encryption: each file encrypted with a fresh data key using AES-256-GCM (nonce per file, object ID as associated data), the data key encrypted by a KMS master key and stored with the object metadata; only the document-processing service's identity may call KMS decrypt; key use logged and alerted on anomalies; master key rotation yearly; files kept only as long as legally required (lesson 4.3) and access via short-lived pre-signed URLs, never public buckets.

## Summary

- Pick the right tool: password hashing, TLS, authenticated encryption, HMAC, signatures, cryptographic randomness.
- Use AEAD (AES-GCM, ChaCha20-Poly1305) with unique nonces and associated data, through high-level libraries.
- Protect keys with KMS or HSM, envelope encryption, separation and rotation; keep TLS verification on.

## Key terms

- **AEAD:** Authenticated encryption with associated data.
- **Nonce:** A number used once per encryption with a key.
- **ECB:** An insecure block cipher mode revealing patterns.
- **HMAC:** A keyed hash for message integrity.
- **KMS:** Key management service.
- **Envelope encryption:** Encrypting data keys with a master key.
- **HSTS:** A header forcing browsers to use HTTPS.
