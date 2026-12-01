---
title: Encryption basics
module: 3
position: 3
minutes: 35
objectives:
  - Distinguish encoding, hashing and encryption
  - Explain symmetric and asymmetric encryption and digital signatures
  - Describe how HTTPS and TLS protect data in transit, and what the padlock does and doesn't mean
  - Protect data at rest with disk encryption, and explain why key management matters
skills: [system-network-defense]
sources:
  - title: "cryptography (Python library) documentation: Fernet"
    url: https://cryptography.io/en/latest/fernet/
  - title: "cryptography documentation: Ed25519 signing"
    url: https://cryptography.io/en/latest/hazmat/primitives/asymmetric/ed25519/
  - title: "OWASP Cryptographic Storage Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html
  - title: "Let's Encrypt: How It Works"
    url: https://letsencrypt.org/how-it-works/
---

## Why this matters

Data travels across networks you don't control (café Wi-Fi, internet providers, other countries) and sits on laptops and servers that can be stolen. **Encryption** keeps it confidential in both situations, and related tools prove that data hasn't been changed and really comes from who it claims to. "Cryptographic failures" are a whole category in the OWASP Top 10. You don't need the mathematics, but you do need to know which tool does what.

## Encoding, hashing, encryption

Three things that are often confused:

| | Purpose | Reversible? | Needs a key? | Example |
| --- | --- | --- | --- | --- |
| **Encoding** | Represent data in another format | Yes, by anyone | No | Base64, UTF-8 |
| **Hashing** | A fingerprint to check integrity (or store passwords) | No | No | SHA-256; Argon2id for passwords |
| **Encryption** | Keep data secret | Yes, with the key | Yes | AES, ChaCha20 |

Encoding is **not** security:

```python
import base64

encoded = base64.b64encode(b"my secret password").decode()
print("Base64:", encoded)
print("Decoded:", base64.b64decode(encoded).decode())
```

```text
Base64: bXkgc2VjcmV0IHBhc3N3b3Jk
Decoded: my secret password
```

Anyone can decode it. If you find "encrypted" passwords that look like this in a config file, they're not protected at all.

Hashing gives a fingerprint: change one byte and the hash changes completely. Software sites publish the SHA-256 hash of their downloads so you can check you got the real, complete file:

```python
import hashlib

data = b"installer contents..."
print(hashlib.sha256(data).hexdigest())
print(hashlib.sha256(data + b"!").hexdigest())
```

```text
d80f1ed43c4686288b8770b12254328360f7c61f9cc6a180d066cb0ab5fb2866
1761d90ae5e8b1e740c7021d05e6b75b0718ac254bb86e5ca2343ba28761d4b9
```

## Symmetric encryption: one shared key

The same key encrypts and decrypts. It's fast, so it's used for the actual data almost everywhere; the standard algorithm is **AES**. Python's `cryptography` library (`pip install cryptography`) offers a safe, simple recipe called Fernet:

```python
from cryptography.fernet import Fernet, InvalidToken

key = Fernet.generate_key()          # keep this secret: whoever has it can decrypt
f = Fernet(key)

token = f.encrypt(b"Patient record: blood type O+")
print(token[:40], "...")
print(f.decrypt(token).decode())

wrong = Fernet(Fernet.generate_key())
try:
    wrong.decrypt(token)
except InvalidToken:
    print("Wrong key: cannot decrypt")
```

```text
b'gAAAAABrDh4bQyUQnxWtik4FaSQCu_U0ZKgJFPCg' ...
Patient record: blood type O+
Wrong key: cannot decrypt
```

(Your token will differ.) Fernet uses AES and also adds an authentication code, so a tampered token is rejected, not decrypted into garbage. The hard part of symmetric encryption is **sharing the key**: how do two parties who've never met agree on a secret key over an insecure network?

## Asymmetric encryption: a key pair

**Asymmetric** (public-key) cryptography uses a **key pair**, exactly like the SSH keys in the Linux course:

- the **public key** can be shared with anyone;
- the **private key** is kept secret.

It enables two things:

1. **Encryption to someone:** data encrypted with Anna's public key can only be decrypted with Anna's private key. In practice this (or a related **key exchange** method) is used to agree on a symmetric key, which then encrypts the data.
2. **Digital signatures:** Anna signs with her private key; anyone can check the signature with her public key. A valid signature proves the message came from the holder of the private key (**authenticity**) and wasn't changed (**integrity**).

```python
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

private_key = Ed25519PrivateKey.generate()   # stays with the signer
public_key = private_key.public_key()        # shared with everyone

message = b"Pay 100 to account 12345"
signature = private_key.sign(message)

public_key.verify(signature, message)        # raises an error if it doesn't match
print("Signature valid: the message is authentic and unchanged")

try:
    public_key.verify(signature, b"Pay 900 to account 99999")
except InvalidSignature:
    print("Signature invalid: the message was changed")
```

```text
Signature valid: the message is authentic and unchanged
Signature invalid: the message was changed
```

Signatures are everywhere: software updates are signed so your computer installs only genuine ones, and HTTPS certificates are signed by certificate authorities.

## Data in transit: HTTPS and TLS

When you visit `https://` sites, **TLS** (Transport Layer Security, current version 1.3) protects the connection:

1. The server sends its **certificate**: its public key and domain name, signed by a **certificate authority (CA)** your browser trusts.
2. The browser checks the signature, the domain name and the dates.
3. Both sides use a key exchange to agree on a fresh symmetric key for this session.
4. All traffic is encrypted and integrity-protected with that key.

Free, automated certificates from CAs such as Let's Encrypt mean every website can and should use HTTPS.

> [!WARNING]
> The padlock means "your connection to **this domain** is encrypted". It does **not** mean the site is honest: phishing sites have padlocks too. Always check the domain (lesson 2.1). And never click through a browser's certificate warning on a site where you log in.

Other protocols do the same job: SSH for remote shells, and VPNs for whole network connections (useful on untrusted Wi-Fi). Encrypt connections to databases and between servers too, not only to browsers.

## Data at rest

- **Full-disk encryption** protects a lost or stolen laptop or phone: BitLocker (Windows), FileVault (macOS), LUKS (Linux); modern phones encrypt by default when a screen lock is set.
- **Databases and backups** with sensitive data can be encrypted too; cloud providers offer this as an option.
- Disk encryption only protects a device that's **off or locked**. Once you're logged in, malware sees your files decrypted, so it's one layer, not the whole answer.

## Keys are everything

Encryption moves the problem from protecting data to protecting **keys**:

- Never put keys in source code or Git; use environment variables or a secrets manager (like database passwords in the SQL course).
- Back up keys safely: a lost key means lost data.
- Limit who and what can use a key, and replace (rotate) keys if they may have leaked.
- **Never invent your own encryption**, and avoid low-level building blocks. Use well-reviewed libraries and high-level recipes like Fernet, and standard protocols like TLS.

## Try it

1. Decode `c2VjdXJpdHkgaXMgYSBwcm9jZXNz` with Python's `base64`. What does that tell you about encoding?
2. Run the Fernet example. Change one character in the middle of the token before decrypting. What happens, and why is that a feature?
3. Run the signature example, then sign a message with one key pair and verify it with another key pair's public key.
4. Click the padlock in your browser on a site you use. Which CA issued its certificate, and when does it expire?
5. Check whether full-disk encryption is turned on on your computer.

## Summary

- Encoding is reversible by anyone; hashing is a one-way fingerprint; encryption is reversible only with the key.
- Symmetric encryption (AES) is fast but needs a shared key; asymmetric key pairs solve key exchange and enable digital signatures.
- TLS protects data in transit using certificates signed by CAs; the padlock doesn't prove a site is honest.
- Full-disk encryption protects devices at rest; keys must be kept out of code, backed up and rotated.
- Use trusted libraries and standard protocols; never invent your own cryptography.

## Key terms

- **Encryption:** Transforming data so only holders of the key can read it.
- **Symmetric encryption:** Encryption that uses the same key to encrypt and decrypt, such as AES.
- **Asymmetric encryption:** Encryption using a public and private key pair.
- **Digital signature:** A value created with a private key that proves authenticity and integrity.
- **TLS:** The protocol that secures HTTPS and many other connections.
- **Certificate authority:** An organisation that signs certificates binding public keys to domain names.
