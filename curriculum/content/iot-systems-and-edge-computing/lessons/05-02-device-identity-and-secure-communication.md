---
title: Device identity and secure communication
module: 5
position: 2
minutes: 35
objectives:
  - Issue device certificates
  - Use mutual TLS for devices
  - Store keys securely in hardware
skills: [iot-security-operations]
sources:
  - title: "cryptography: X.509 reference"
    url: https://cryptography.io/en/latest/x509/
  - title: "AWS IoT Core: X.509 client certificates"
    url: https://docs.aws.amazon.com/iot/latest/developerguide/x509-client-certs.html
  - title: "Trusted Computing Group: TPM and DICE"
    url: https://trustedcomputinggroup.org/
---

## Why this matters

Every device must prove **who it is** to the platform, and the platform must prove who it is to the device; otherwise attackers impersonate devices to inject false data or impersonate servers to hijack devices. Per-device identities with **X.509 certificates** and **mutual TLS** are the industry standard; keys stored in **secure hardware** can't be extracted even with the device in hand.

## Identity options

| Method | Strength | Notes |
|---|---|---|
| Shared password or API key for all devices | Very weak | One leak compromises all; forbidden by laws when user-facing |
| Per-device symmetric key (SAS token, PSK) | Medium | Simple, but server must store every key securely |
| Per-device **X.509 certificate** with private key on the device | Strong | Standard for AWS IoT, Azure IoT, most brokers; supports revocation |
| Certificate with key in a **secure element / TPM / TrustZone** | Strongest | Private key never leaves hardware |

## A device PKI in code

A typical design: a **root CA** (offline), an intermediate **manufacturing CA** that signs device certificates, and each device holding its own key pair with the device ID in the certificate subject:

```python
from datetime import datetime, timedelta, timezone
from cryptography import x509
from cryptography.x509.oid import NameOID, ExtendedKeyUsageOID
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec

now = datetime(2026, 12, 23, tzinfo=timezone.utc)
def name(cn): return x509.Name([x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Example Devices"), x509.NameAttribute(NameOID.COMMON_NAME, cn)])

ca_key = ec.generate_private_key(ec.SECP256R1())
ca_cert = (x509.CertificateBuilder().subject_name(name("Example Manufacturing CA")).issuer_name(name("Example Manufacturing CA"))
           .public_key(ca_key.public_key()).serial_number(x509.random_serial_number())
           .not_valid_before(now).not_valid_after(now + timedelta(days=3650))
           .add_extension(x509.BasicConstraints(ca=True, path_length=0), critical=True).sign(ca_key, hashes.SHA256()))

device_key = ec.generate_private_key(ec.SECP256R1())          # on a real device: generated inside the secure element
device_cert = (x509.CertificateBuilder().subject_name(name("sensor-00A4F2")).issuer_name(ca_cert.subject)
               .public_key(device_key.public_key()).serial_number(x509.random_serial_number())
               .not_valid_before(now).not_valid_after(now + timedelta(days=3650))
               .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
               .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.CLIENT_AUTH]), critical=False)
               .sign(ca_key, hashes.SHA256()))

print("device subject:", device_cert.subject.rfc4514_string())
print("issuer:        ", device_cert.issuer.rfc4514_string())
print("valid until:   ", device_cert.not_valid_after_utc.date(), "| usage:", [u._name for u in device_cert.extensions.get_extension_for_class(x509.ExtendedKeyUsage).value])
device_cert.verify_directly_issued_by(ca_cert)
print("signature check against manufacturing CA: OK")

forged_ca = ec.generate_private_key(ec.SECP256R1())
fake = (x509.CertificateBuilder().subject_name(name("sensor-00A4F2")).issuer_name(ca_cert.subject).public_key(device_key.public_key())
        .serial_number(1).not_valid_before(now).not_valid_after(now + timedelta(days=1)).sign(forged_ca, hashes.SHA256()))
try:
    fake.verify_directly_issued_by(ca_cert)
except Exception as e:
    print("forged certificate rejected:", type(e).__name__)
```

```text
device subject: CN=sensor-00A4F2,O=Example Devices
issuer:         CN=Example Manufacturing CA,O=Example Devices
valid until:    2036-12-20 | usage: ['clientAuth']
signature check against manufacturing CA: OK
forged certificate rejected: InvalidSignature
```

The platform trusts the manufacturing CA, so any device with a certificate it signed can connect, and the device ID comes from the certificate, not from a claim in the message. A certificate signed by anyone else fails verification.

## Mutual TLS

With **mTLS**, during the TLS handshake the server presents its certificate (device verifies it against a pinned CA), and the device presents its certificate (server verifies it against the manufacturing CA). The broker then maps the certificate to a device identity and applies **ACLs** (device `sensor-00A4F2` may publish only to its own topics). Use TLS 1.2 or 1.3 with modern cipher suites; constrained devices often use ECDSA P-256 for smaller keys and faster operations.

## Secure key storage

- **Secure elements** (for example Microchip ATECC608, NXP SE050), **TPMs** on gateways, and **TrustZone/TEE** on MCUs generate and store keys so they can't be read out.
- **DICE** (Device Identifier Composition Engine) derives identities from a unique device secret and the measured firmware.
- Without hardware, at least use the MCU's flash protection and disable debug ports in production.

## Certificate lifecycle

Plan for **rotation** (operational certificates with shorter lives renewed automatically), **revocation** (CRLs, OCSP, or simply disabling the device in the registry), **CA compromise** recovery, and devices that sleep for months (allow clock uncertainty when checking validity).

## Common mistakes

- **Keys generated on a factory PC** and copied to devices.
- **No server certificate validation** on the device (accepting any server).
- **Trusting device IDs in payloads** rather than certificates.
- **Certificates that expire in the field** with no renewal path.
- **Debug ports left enabled**, exposing keys.

## Try it

An attacker buys one of your sensors and extracts its private key from flash. What's the impact and how do you limit it?

Possible answer: with per-device certificates the attacker can impersonate only that one device (publishing false data for it, within its ACLs); revoke or disable that certificate in the registry. With a shared key, every device would be compromised. Limit future risk with secure elements (keys not extractable), disabled debug ports, flash read protection, anomaly detection on device behaviour, and strict per-device ACLs.

## Summary

- Give every device its own identity, ideally an X.509 certificate with the private key in secure hardware.
- Use a device PKI (offline root, manufacturing CA) and mutual TLS; derive identity from the certificate and enforce per-device ACLs.
- Plan for rotation, revocation and CA compromise; disable debug ports and protect flash.

## Key terms

- **X.509 certificate:** A signed document binding a public key to an identity.
- **Mutual TLS (mTLS):** TLS where both client and server authenticate with certificates.
- **Secure element:** A tamper-resistant chip storing keys.
- **Certificate revocation:** Marking a certificate as no longer trusted.
- **Manufacturing CA:** The CA that signs device certificates at production.
