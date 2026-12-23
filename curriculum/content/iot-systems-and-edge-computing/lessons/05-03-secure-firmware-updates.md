---
title: Secure firmware updates
module: 5
position: 3
minutes: 35
objectives:
  - Design signed OTA updates
  - Use secure boot and A/B partitions
  - Roll out updates safely
skills: [iot-security-operations]
sources:
  - title: "RFC 9019: A Firmware Update Architecture for IoT (SUIT)"
    url: https://www.rfc-editor.org/rfc/rfc9019
  - title: "MCUboot documentation"
    url: https://docs.mcuboot.com/
  - title: "The Update Framework (TUF)"
    url: https://theupdateframework.io/
---

## Why this matters

Every connected device will need updates: security fixes, bug fixes, new features, improved ML models. Over-the-air (OTA) updates are also the most dangerous capability you build: a malicious update can take over the whole fleet, and a faulty one can **brick** thousands of devices in the field. Updates must be authentic, safe to fail and rolled out gradually.

## Building blocks

- **Code signing**: the vendor signs firmware with a private key kept in an HSM; devices hold only the public key and refuse anything unsigned.
- **Secure boot**: the bootloader (in protected ROM/flash) verifies the firmware signature on every boot, forming a **chain of trust** from hardware.
- **Anti-rollback**: a monotonic version counter prevents installing older, vulnerable firmware even if it's validly signed.
- **A/B (dual-bank) partitions**: the new image is written to the inactive slot; the device boots it in "trial" mode and only confirms it after self-tests pass, otherwise it reverts automatically (MCUboot, RAUC, Mender, SWUpdate).
- **Manifests**: metadata (version, hash, size, target hardware, dependencies) signed together with the image (IETF **SUIT** for constrained devices; **TUF** and Uptane for repositories and vehicles).
- **Delta updates** to save bandwidth on constrained links.

## Signing and verifying

```python
import hashlib, json
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.exceptions import InvalidSignature

signing_key = Ed25519PrivateKey.generate()              # in production: inside an HSM, never on a build laptop
device_trusted_public_key = signing_key.public_key()      # baked into the bootloader

firmware = b"\x7fELF" + bytes(range(256)) * 400            # stand-in for a firmware image
manifest = {"product": "sensor-v2", "version": 241, "size": len(firmware), "sha256": hashlib.sha256(firmware).hexdigest()}
manifest_bytes = json.dumps(manifest, sort_keys=True).encode()
signature = signing_key.sign(manifest_bytes)

def device_accepts(manifest_bytes, signature, image, current_version, product="sensor-v2"):
    try:
        device_trusted_public_key.verify(signature, manifest_bytes)
    except InvalidSignature:
        return "rejected: bad signature"
    m = json.loads(manifest_bytes)
    if m["product"] != product: return "rejected: wrong product"
    if m["version"] <= current_version: return "rejected: rollback or same version"
    if len(image) != m["size"] or hashlib.sha256(image).hexdigest() != m["sha256"]: return "rejected: image doesn't match manifest"
    return f"accepted: install v{m['version']} to inactive slot, boot in trial mode"

tampered = bytearray(firmware); tampered[1000] ^= 0xFF
evil_manifest = json.dumps({**manifest, "version": 999}, sort_keys=True).encode()
cases = {
    "genuine update": (manifest_bytes, signature, firmware, 230),
    "tampered image": (manifest_bytes, signature, bytes(tampered), 230),
    "edited manifest (version 999)": (evil_manifest, signature, firmware, 230),
    "old signed firmware on newer device": (manifest_bytes, signature, firmware, 245),
}
for name, args in cases.items():
    print(f"{name:38} -> {device_accepts(*args)}")
```

```text
genuine update                         -> accepted: install v241 to inactive slot, boot in trial mode
tampered image                         -> rejected: image doesn't match manifest
edited manifest (version 999)          -> rejected: bad signature
old signed firmware on newer device    -> rejected: rollback or same version
```

Each check blocks a different attack: tampering, manifest editing and downgrade. On real devices the same logic lives in the bootloader and update agent, with the public key in protected memory.

## Rolling out safely

1. **Test** on lab devices with the same hardware revisions.
2. **Canary**: release to a small group (for example 1%, including internal devices), monitor crash rates, connectivity, battery drain and key metrics.
3. **Staged rollout**: 1% → 10% → 50% → 100%, pausing automatically if health metrics degrade.
4. **Respect constraints**: battery level (don't update below a threshold), user activity, maintenance windows (industrial), bandwidth costs.
5. **Report**: track versions across the fleet; know which devices are vulnerable.
6. **Plan for failure**: automatic rollback, a recovery mode, and the ability to stop a rollout instantly.

The 2024 CrowdStrike incident, where a faulty update to Windows endpoints crashed about 8.5 million machines at once, showed why staged rollouts matter for any fleet.

## Key management

Protect signing keys in HSMs with access control and audit, separate keys per product, require multi-person approval for release signing, and plan **key rotation** (devices may need to trust a new key, which should be signed by the old one) and what to do if a key is compromised.

## Common mistakes

- **Unsigned updates** or verification only of a checksum (which attackers recompute).
- **Single-slot updates** that brick devices on power loss.
- **No anti-rollback.**
- **Updating 100% of the fleet at once.**
- **Signing keys on developer laptops** or in CI secrets without HSM protection.

## Try it

A LoRaWAN soil sensor has 256 KB flash and sends 20 messages a day. How would you update its firmware?

Possible answer: LoRaWAN FUOTA (fragmented data block transport with multicast) is slow, so updates should be rare and small: use delta updates, a signed SUIT manifest, MCUboot with an external or internal secondary slot, anti-rollback counters, and multicast sessions scheduled overnight in Class C or B; alternatively update during maintenance visits via BLE. Canary on a few field devices first, and keep the update agent tested for interrupted transfers.

## Summary

- OTA updates need signing (keys in HSMs), secure boot, anti-rollback, A/B slots with trial boot and automatic rollback, and signed manifests.
- The device checks signature, product, version and image hash; each check blocks a different attack.
- Roll out in stages with health monitoring and instant stop; manage signing keys carefully.

## Key terms

- **OTA:** Over-the-air update.
- **Secure boot:** Verifying firmware signatures at boot.
- **Anti-rollback:** Preventing installation of older firmware.
- **A/B partitions:** Two firmware slots for safe updates.
- **Manifest:** Signed metadata describing an update.
- **Canary release:** Releasing to a small group first.
