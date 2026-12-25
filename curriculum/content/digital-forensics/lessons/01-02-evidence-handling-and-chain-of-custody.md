---
title: Evidence handling and chain of custody
module: 1
position: 2
minutes: 35
objectives:
  - Preserve evidence integrity with hashes
  - Document chain of custody
  - Avoid contaminating evidence
skills: [forensic-evidence-handling]
sources:
  - title: "NIST: Digital evidence preservation (NISTIR 8387)"
    url: https://csrc.nist.gov/pubs/ir/8387/final
  - title: "NIST SP 800-86: Guide to integrating forensic techniques into incident response"
    url: https://csrc.nist.gov/pubs/sp/800/86/final
  - title: "SWGDE: Best practices for computer forensic acquisitions"
    url: https://www.swgde.org/documents/published-complete-listing/
---

## Why this matters

Evidence is only as good as the proof that it hasn't changed. If a defence lawyer can show that nobody knows who handled a hard drive for three days, or that the image analysed doesn't match what was seized, the findings can be thrown out however strong they looked. Two tools make evidence trustworthy: **cryptographic hashes**, which prove that data is bit-for-bit unchanged, and the **chain of custody**, which records who had the evidence, when, where and why, from seizure to court.

## Hashes prove integrity

A cryptographic hash (SHA-256 today; MD5 and SHA-1 are still recorded for compatibility but are broken for collision resistance) is a fingerprint of data. Change one bit and the hash changes completely. Examiners hash the original at acquisition, hash the copy, and re-hash before and after analysis.

```python
import hashlib, os, tempfile
def hashes(path):
    h = {"md5": hashlib.md5(), "sha1": hashlib.sha1(), "sha256": hashlib.sha256()}
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            for x in h.values(): x.update(chunk)
    return {k: v.hexdigest() for k, v in h.items()}

d = tempfile.mkdtemp()
evidence = os.path.join(d, "usb_image.dd")
with open(evidence, "wb") as f: f.write(bytes(range(256)) * 16_000)   # a 4 MB stand-in "image"
acquired = hashes(evidence)
print("at acquisition sha256:", acquired["sha256"])

copy = os.path.join(d, "working_copy.dd")
open(copy, "wb").write(open(evidence, "rb").read())
print("working copy matches: ", hashes(copy)["sha256"] == acquired["sha256"])

with open(copy, "r+b") as f: f.seek(1_000_000); b = f.read(1); f.seek(1_000_000); f.write(bytes([b[0] ^ 1]))   # flip ONE bit
changed = hashes(copy)["sha256"]
print("after flipping 1 bit:  ", changed)
print("matches acquisition:  ", changed == acquired["sha256"])
diff_bits = bin(int(changed, 16) ^ int(acquired["sha256"], 16)).count("1")
print(f"hash bits that changed: {diff_bits} of 256")
```

```text
at acquisition sha256: 8e44ff94b68fcb096a8d5cdb8f1cc78a9c475845f11a8d676f39c9537ed231e0
working copy matches:  True
after flipping 1 bit:   06eced8f6d431d5b685b8a534c6dfb693630ad735b9f5217512096a572ef2a30
matches acquisition:   False
hash bits that changed: 130 of 256
```

A single flipped bit (as could happen if a system mounted the drive and updated an access time) changed about half the hash bits. That's why acquisition uses **write blockers** (hardware or software that prevents any writes to the source) and why every copy is verified.

## Chain of custody

A chain of custody form (paper or a case-management system) records for each item:

| Field | Example |
|---|---|
| Item ID and description | EV-2026-014-01: SanDisk 64 GB USB drive, serial 4C53..., blue |
| Where and how collected | Desk drawer, office 3.12, by A. Rahimi, photographed in place |
| Date and time (with time zone) | 2026-11-30 09:42 UTC+03:00 |
| Hashes | SHA-256 of the image, verified |
| Each transfer | From, to, date and time, purpose, signatures |
| Storage | Evidence locker 2, sealed bag 00731 |

Seal physical items in tamper-evident bags, photograph them, and limit access. For digital-only evidence (logs, cloud exports), record source, method, time and hashes in the same way.

## Avoiding contamination

- **Don't browse the original**: booting a suspect computer or opening files changes timestamps, logs and swap.
- **Use write blockers** for disks; for phones, isolate from networks (airplane mode or a Faraday bag) to stop remote wiping and incoming data.
- **Live systems**: if you must interact (memory capture, encrypted volumes), document every command and its effect.
- **Clean tools and media**: wipe and verify destination drives before use.
- **Separate case data** so evidence from different cases never mixes.

## Common mistakes

- **No hash at acquisition**, so integrity can't be proven later.
- **Gaps in the custody record.**
- **Relying only on MD5** without SHA-256.
- **Plugging a suspect drive into a normal workstation** that auto-mounts it.
- **Incorrect or missing time zones** in records.

## Try it

You receive an image file from a colleague by courier with a note "SHA-256 a3f9...". Your hash of the received file is different. What do you do?

Possible answer: don't analyse it as if it were valid. Re-hash to rule out your own error; check the file size and whether you hashed the same file (an E01 container versus the raw data inside it give different hashes; tools report the hash of the acquired data); contact the colleague to compare their verification log; if the mismatch stands, record it in the case notes and obtain a fresh, verified copy from the original source. Document everything: the mismatch itself is part of the record.

## Summary

- Cryptographic hashes (SHA-256) prove evidence is unchanged; hash at acquisition, verify copies and re-verify around analysis.
- Chain of custody documents every handover with times, people, purpose and storage.
- Prevent contamination with write blockers, network isolation, documented live actions and clean media.

## Key terms

- **Cryptographic hash:** A fixed-length fingerprint of data that changes completely with any modification.
- **Chain of custody:** The documented history of evidence handling.
- **Write blocker:** A device or software preventing writes to evidence media.
- **Tamper-evident bag:** Packaging that shows if it has been opened.
- **Faraday bag:** A shielded bag that blocks radio signals.
