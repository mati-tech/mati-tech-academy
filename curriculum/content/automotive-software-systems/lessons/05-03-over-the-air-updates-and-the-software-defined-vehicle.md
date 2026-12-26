---
title: Over-the-air updates and the software-defined vehicle
module: 5
position: 3
minutes: 45
objectives:
  - Design reliable OTA updates
  - Meet UN R156 requirements
  - Explain central compute and services
skills: [automotive-software-development, automotive-safety-security]
sources:
  - title: "Uptane: securing software updates for automobiles (standard and design)"
    url: https://uptane.org/
  - title: "UK Vehicle Certification Agency: Cyber security and software updating (UN R155 and R156)"
    url: https://www.vehicle-certification-agency.gov.uk/connected-and-automated-vehicles/cyber-security-and-software-updating/
  - title: "Uptane Standard for Design and Implementation 2.1.0"
    url: https://uptane.org/papers/uptane-standard.2.1.0.pdf
---

## Why this matters

Over-the-air (OTA) updates turn a car into a product that improves after sale: bug and security fixes, better range, new features, even performance upgrades. They're also one of the riskiest operations in a vehicle's life: an update that fails halfway can leave a car undrivable, a malicious update could take over a fleet, and an update that changes safety behaviour must be validated and approved. **UN Regulation No. 156** requires a certified **software update management system (SUMS)** for type approval in many markets, and secure update frameworks such as **Uptane** define how to protect the process.

## Requirements for safe OTA updates

- **Authenticity and integrity**: every image signed; vehicles verify signatures with keys anchored in hardware; metadata prevents rollback to vulnerable versions and freeze attacks (Uptane separates an offline-key "image repository" from an online "director" so a single server compromise isn't enough).
- **Robustness**: **A/B partitions** (install to the inactive bank while driving, switch at the next start, roll back if the new software fails to boot or self-test); power-loss tolerance.
- **Safety conditions**: install only when the vehicle is parked, with enough battery, gear in park, driver informed; some updates need the driver's consent.
- **Compatibility**: dependency management across ECUs (a new brake ECU version may require a new gateway configuration); campaign staging.
- **Regulatory**: R156 requires documentation of each update, its impact on type-approved systems, the vehicle's software identification (RXSWIN), and protection of the update process.

## An update with A/B banks

The example simulates an update: verifying an Ed25519 signature on the image, rejecting a tampered image, installing to the inactive bank (with a power loss in the middle of one attempt), booting the new version with a health check, and rolling back when a faulty version fails it:

```python
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.exceptions import InvalidSignature
import hashlib
signing_key = Ed25519PrivateKey.generate(); vehicle_trust_anchor = signing_key.public_key()   # private key stays in the backend HSM
def release(version, healthy=True):
    image = f"ECU firmware {version} ".encode() * 2000 + (b"OK" if healthy else b"BUG")
    return {"version": version, "image": image, "sig": signing_key.sign(hashlib.sha256(image).digest())}
class ECU:
    def __init__(self): self.banks = {"A": release("1.4.0"), "B": None}; self.active = "A"; self.min_version = (1, 4, 0)
    def verify(self, pkg):
        try: vehicle_trust_anchor.verify(pkg["sig"], hashlib.sha256(pkg["image"]).digest())
        except InvalidSignature: return "signature invalid"
        if tuple(map(int, pkg["version"].split("."))) < self.min_version: return "rollback to an older version refused"
        return None
    def install(self, pkg, power_loss=False):
        if (err := self.verify(pkg)): return f"rejected: {err}"
        inactive = "B" if self.active == "A" else "A"
        if power_loss: self.banks[inactive] = None; return f"power lost while writing bank {inactive}; still running {self.banks[self.active]['version']} from bank {self.active}"
        self.banks[inactive] = pkg
        previous = self.active; self.active = inactive                       # switch at next start
        if not self.banks[self.active]["image"].endswith(b"OK"):              # boot health check / self-test fails
            self.active = previous; return f"new {pkg['version']} failed its health check; rolled back to {self.banks[previous]['version']}"
        self.min_version = tuple(map(int, pkg["version"].split(".")))
        return f"running {pkg['version']} from bank {self.active}; old version kept in the other bank"
ecu = ECU()
good = release("1.5.0")
tampered = dict(good, image=good["image"].replace(b"OK", b"XX"))
print("1.", ecu.install(tampered))
print("2.", ecu.install(good, power_loss=True))
print("3.", ecu.install(good))
print("4.", ecu.install(release("1.6.0", healthy=False)))
print("5.", ecu.install(release("1.4.0")))
print(f"image size {len(good['image']):,} bytes; a delta update containing only changed blocks would be far smaller")
```

```text
1. rejected: signature invalid
2. power lost while writing bank B; still running 1.4.0 from bank A
3. running 1.5.0 from bank B; old version kept in the other bank
4. new 1.6.0 failed its health check; rolled back to 1.5.0
5. rejected: rollback to an older version refused
image size 38,002 bytes; a delta update containing only changed blocks would be far smaller
```

The tampered image is rejected before anything is written. A power loss during installation only affects the inactive bank, so the car keeps running the old version and the update can simply be retried. A version that fails its health check is rolled back automatically. And an attempt to install an older, possibly vulnerable version is refused by the anti-rollback check. Real systems add encrypted images, delta updates, campaign management, vehicle-wide coordination across many ECUs, and reporting of results to the backend.

## The software-defined vehicle

- **Central compute** platforms run many functions on a few powerful computers with hypervisors and containers, separating safety-critical real-time partitions from infotainment and services.
- **Hardware abstraction and service APIs** (vehicle signal specifications such as COVESA VSS, SOME/IP or DDS services) let software be developed and updated independently of specific ECUs.
- **Cloud-native practices** (CI/CD, virtual ECUs, digital twins) speed up development, with safety and security processes integrated rather than bypassed.
- **Features on demand** and subscriptions raise business, legal and customer-acceptance questions alongside technical ones.

## Common mistakes

- **Single-bank updates** that can brick ECUs on failure.
- **Signature checks without anti-rollback.**
- **Updating while driving** or with low battery.
- **No cross-ECU compatibility checks.**
- **Treating OTA as an IT deployment** without safety validation and type-approval impact assessment.

## Try it

An OTA campaign updates the braking ECU and the central gateway together. What could go wrong, and how would you design the campaign?

Possible answer: one ECU updates and the other fails, leaving incompatible versions (for example the brake ECU sends a new message layout the old gateway doesn't route); power loss or a failed health check in the middle; the update changing safety-relevant behaviour. Design: declare the dependency so the campaign installs both to inactive banks first, verifies both, then switches together at the next start and rolls back both if either fails; install only when parked with sufficient battery; validate the combined software set before release; document the change and its impact on type approval under R156; stage the rollout (small percentage first) and monitor results.

## Summary

- OTA updates need signed images with anti-rollback, robust A/B installation with health checks and rollback, and safe installation conditions.
- UN R156 requires a software update management system; Uptane defines a compromise-resilient update security design.
- The software-defined vehicle centralises compute and decouples software from hardware, enabling continuous improvement with disciplined engineering.

## Key terms

- **OTA:** Over-the-air software update.
- **A/B partitions:** Two memory banks allowing installation to the inactive one and rollback.
- **Anti-rollback:** Refusing to install older software versions.
- **SUMS:** Software update management system (UN R156).
- **Uptane:** A security framework for automotive software updates.
