---
title: Acquiring evidence
module: 1
position: 3
minutes: 40
objectives:
  - Follow the order of volatility
  - Image disks and memory
  - Verify acquisitions
skills: [forensic-evidence-handling]
sources:
  - title: "RFC 3227: Guidelines for evidence collection and archiving"
    url: https://www.rfc-editor.org/rfc/rfc3227
  - title: "Microsoft AVML: Acquire volatile memory for Linux"
    url: https://github.com/microsoft/avml
  - title: "libewf: Expert Witness Compression Format (E01)"
    url: https://github.com/libyal/libewf
---

## Why this matters

Acquisition is the one step you can't redo. If memory isn't captured before a machine is shut down, the running malware, open network connections and decryption keys are gone for good. If a disk image is incomplete or unverified, every later finding is in doubt. Good acquisition decides **what** to collect first, collects it with **minimal change**, and **proves** the copy matches the source.

## The order of volatility

RFC 3227 says to collect evidence from the most volatile (shortest-lived) to the least:

1. CPU registers and cache (rarely practical)
2. **Memory**: processes, network connections, logged-in users, encryption keys, kernel state
3. Network state: ARP cache, routing tables, active connections
4. Running processes and temporary file systems
5. **Disk**
6. Remote logs and monitoring data (which may roll over within days)
7. Physical configuration, network topology, archival media

So for a running, compromised server: capture memory first (with tools like WinPmem, AVML or LiME), collect volatile state, then decide whether to pull the plug (preserving disk state but losing memory) or shut down cleanly (which may trigger malware clean-up or change files). Also ask early for cloud and firewall logs before retention deletes them.

## Imaging a disk

A forensic image is a bit-for-bit copy of the whole device, including unallocated space and slack, not just the visible files. Common formats: **raw** (`.dd`, `.img`: simple, no metadata), **E01** (Expert Witness Format: compressed, with case metadata and embedded hashes), **AFF4**. Tools: `dd`/`dcfldd`/`dc3dd`, `ewfacquire`, FTK Imager, Guymager, hardware imagers with built-in write blockers.

The example below builds a small ext4 "USB drive", then acquires it the way imaging tools do: read in blocks, hash while copying, log the acquisition, and verify.

```python
import hashlib, os, subprocess, tempfile, time, json
d = tempfile.mkdtemp()
os.makedirs(f"{d}/src/Documents"); os.makedirs(f"{d}/src/Pictures")
open(f"{d}/src/Documents/plan.txt", "w").write("Project Orion launch plan\n" * 200)
open(f"{d}/src/Pictures/site.png", "wb").write(b"\x89PNG\r\n\x1a\n" + os.urandom(20_000))
device = f"{d}/usb_device.raw"                                     # stands in for /dev/sdb behind a write blocker
subprocess.run(["truncate", "-s", "16M", device], check=True)
subprocess.run(["mkfs.ext4", "-q", "-F", "-L", "USB_EVIDENCE", "-d", f"{d}/src", device], check=True)

def acquire(src, dst, block=1 << 20):
    sha, md5, n, t0 = hashlib.sha256(), hashlib.md5(), 0, time.time()
    with open(src, "rb") as fi, open(dst, "wb") as fo:
        while chunk := fi.read(block):
            fo.write(chunk); sha.update(chunk); md5.update(chunk); n += len(chunk)
    return {"source": "usb_device.raw", "image": os.path.basename(dst), "bytes": n, "sectors_512": n // 512,
            "sha256": sha.hexdigest(), "md5": md5.hexdigest(), "seconds": round(time.time() - t0, 2), "read_errors": 0}

log = acquire(device, f"{d}/EV-2026-014-01.dd")
print(json.dumps({k: v for k, v in log.items() if k != "seconds"}, indent=1))
verify = hashlib.sha256(open(f"{d}/EV-2026-014-01.dd", "rb").read()).hexdigest()
print("verification of image:", "MATCH" if verify == log["sha256"] else "MISMATCH")
print("file system found in image:", subprocess.run(["file", "-b", f"{d}/EV-2026-014-01.dd"], capture_output=True, text=True).stdout.strip()[:60])
```

```text
{
 "source": "usb_device.raw",
 "image": "EV-2026-014-01.dd",
 "bytes": 16777216,
 "sectors_512": 32768,
 "sha256": "209095b409d634e2fcac87b8f01279954d6634951201bcd6ae8e35a594a5e59c",
 "md5": "d5b5969fa5557f22a80cbddb4e51ccc4",
 "read_errors": 0
}
verification of image: MATCH
file system found in image: Linux rev 1.0 ext4 filesystem data, UUID=44dabc4a-7d05-4bf9-
```

Real acquisitions also record: examiner, case number, device make, model and serial, write blocker used, tool and version, start and end times, and any read errors (failing drives may need tools like `ddrescue` that retry and map bad sectors).

## Special situations

- **Encrypted disks** (BitLocker, FileVault, LUKS): if the system is running and unlocked, a live logical acquisition or memory capture (which may hold keys) may be the only way; recovery keys may be available from the organisation (Entra ID, MDM).
- **SSDs and TRIM**: deleted data may be erased by the drive itself soon after deletion; acquire quickly.
- **Servers and RAID**: image logical volumes, or acquire selectively (targeted collection with tools like KAPE or Velociraptor) when full images are impractical.
- **Cloud and SaaS**: export logs and snapshots through provider APIs (lesson 5.2).
- **Phones**: specialised extraction tools (lesson 5.1).

## Common mistakes

- **Shutting down before capturing memory.**
- **Copying files instead of imaging** (missing deleted data, slack and metadata).
- **No verification hash.**
- **Imaging to unprepared media** that contains old data.
- **Delaying log collection** until retention has deleted it.

## Try it

A web server is suspected of being compromised and is still running. The business wants it back online within two hours. Plan your acquisition.

Possible answer: (1) capture memory with AVML or LiME to external storage, hash it; (2) collect volatile data (processes, connections, logged-in users, open files) with a trusted toolkit, recording commands; (3) request firewall, load balancer and cloud logs now; (4) take a disk image or a cloud snapshot of the volumes (fast, and verifiable via hashes of the exported image), then hand the system back for rebuilding from a clean image; (5) analyse the copies offline. Document everything with times.

## Summary

- Follow the order of volatility: memory and network state before disk, and request remote logs early.
- Forensic images copy whole devices (raw, E01, AFF4), hashed during acquisition and verified afterwards.
- Encryption, SSD TRIM, large servers, cloud and phones need adapted methods; document every step.

## Key terms

- **Order of volatility:** Collecting the shortest-lived evidence first.
- **Forensic image:** A bit-for-bit copy of a storage device.
- **E01:** Expert Witness Format, a compressed image with metadata and hashes.
- **Live acquisition:** Collecting evidence from a running system.
- **TRIM:** An SSD command that lets the drive erase deleted blocks.
