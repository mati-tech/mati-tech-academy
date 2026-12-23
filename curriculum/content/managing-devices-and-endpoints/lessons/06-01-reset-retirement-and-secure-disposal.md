---
title: Reset, retirement and secure disposal
module: 6
position: 1
minutes: 30
objectives:
  - Choose between wipe, retire and reset
  - Sanitise media following NIST SP 800-88
  - Handle lost and stolen devices
skills: [endpoint-security-compliance]
sources:
  - title: "NIST SP 800-88 Rev. 2: Guidelines for media sanitization"
    url: https://csrc.nist.gov/pubs/sp/800/88/r2/final
  - title: "Microsoft Learn: Remove devices by using wipe, retire, or manually unenrolling"
    url: https://learn.microsoft.com/en-us/mem/intune/remote-actions/devices-wipe
  - title: "Microsoft Learn: Remove Autopilot device registration"
    url: https://learn.microsoft.com/en-us/autopilot/registration-overview
---

## Why this matters

Devices leave the organisation all the time: employees leave, laptops are replaced, phones are lost, leased devices go back. Each exit is a chance for data to leak, whether through a resold laptop with readable disks, a forgotten phone still syncing email, or a device that still holds valid certificates. A clear process for each case keeps data safe and the inventory accurate.

## Wipe, retire, reset

| Action | What happens | Use when |
|---|---|---|
| **Retire** (selective wipe) | Removes company data, apps, profiles and management; personal data stays | BYOD device of a leaver; app-protected data on personal phones |
| **Wipe** (factory reset) | Erases the device completely | Corporate device lost, stolen, or leaving the organisation |
| **Autopilot reset / fresh start** | Resets the OS but keeps the device registered and managed | Reassigning a corporate laptop to a new user; fixing a broken device |
| **Delete from console** | Removes the record only, no action on the device | Cleaning up devices already wiped or destroyed |

For a device that will be **resold or returned** (lease end), also remove its **Autopilot/ADE registration**, otherwise it will enrol into your tenant for its next owner. For devices staying in the organisation, keep the registration.

## Media sanitisation

Factory reset isn't always sanitisation. **NIST SP 800-88** defines three levels:

- **Clear**: overwrite user-addressable storage with standard commands (protects against simple recovery tools).
- **Purge**: techniques that resist laboratory recovery, such as the drive's built-in **secure erase** or **cryptographic erase** (destroying the encryption key of a self-encrypting or BitLocker/FileVault-encrypted drive).
- **Destroy**: shredding, disintegrating, incinerating; required for some classified data or failed drives that can't be purged.

Because modern devices are encrypted (lesson 4.1), a wipe that discards the keys is effectively a cryptographic erase, which is why encryption matters even for disposal. For SSDs, overwriting the visible blocks isn't reliable (wear levelling keeps old copies), so use purge methods. Always **verify** a sample and keep a **record**:

```python
import json, hashlib
from datetime import date

def sanitisation_record(serial, model, media, method, verified_by, outcome, destination):
    record = {
        "serial": serial, "model": model, "media": media,
        "category": {"crypto-erase": "purge", "nvme-sanitize": "purge", "overwrite": "clear", "shred": "destroy"}[method],
        "method": method, "date": date(2026, 12, 23).isoformat(),
        "verified_by": verified_by, "verification": outcome, "destination": destination,
        "autopilot_registration_removed": destination in ("resale", "lease return", "recycler"),
        "removed_from_mdm_and_directory": True,
    }
    record["record_hash"] = hashlib.sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()[:16]
    return record

r1 = sanitisation_record("5CG01", "EliteBook 840 G8", "NVMe SSD 512 GB", "nvme-sanitize", "a.kuznetsov", "sample read shows no data", "resale")
r2 = sanitisation_record("C02X9", "MacBook Air (failed board)", "soldered SSD", "shred", "vendor RecycleCo, certificate 2026-1187", "certificate received", "recycler")
for r in (r1, r2):
    print(json.dumps(r, ensure_ascii=False))
```

```text
{"serial": "5CG01", "model": "EliteBook 840 G8", "media": "NVMe SSD 512 GB", "category": "purge", "method": "nvme-sanitize", "date": "2026-12-23", "verified_by": "a.kuznetsov", "verification": "sample read shows no data", "destination": "resale", "autopilot_registration_removed": true, "removed_from_mdm_and_directory": true, "record_hash": "802b5f6f30f5ea39"}
{"serial": "C02X9", "model": "MacBook Air (failed board)", "media": "soldered SSD", "category": "destroy", "method": "shred", "date": "2026-12-23", "verified_by": "vendor RecycleCo, certificate 2026-1187", "verification": "certificate received", "destination": "recycler", "autopilot_registration_removed": true, "removed_from_mdm_and_directory": true, "record_hash": "d170666aab45b70c"}
```

Certified disposal vendors provide **certificates of sanitisation/destruction** listing serial numbers; reconcile them against your inventory. E-waste rules also apply (WEEE in the EU, national regulations elsewhere).

## Lost and stolen devices

1. User reports immediately (make this easy and blame-free).
2. **Lock** the device and, for mobile, use **lost mode** and locate if appropriate.
3. **Revoke access**: sign out sessions and reset the user's credentials if the device was unlocked or credentials may be stored; revoke device certificates.
4. **Wipe** if recovery is unlikely (encryption already protects data at rest).
5. **Record** the incident; assess whether personal data was at risk and whether a **breach notification** is required (GDPR: 72 hours to the authority if risk; 152-FZ: notification to Roskomnadzor within 24 hours of discovering an incident affecting personal data).
6. Keep the Autopilot/ADE registration so a reset device enrols back into your management.

## Leaver process

HR triggers a workflow: account disabled at the right time, devices listed from inventory, return arranged (courier for remote staff), corporate devices wiped or reset for reuse after return, BYOD retired, licences reclaimed, inventory updated. Unreturned devices are escalated, locked and eventually wiped.

## Common mistakes

- **Reselling devices without removing Autopilot/ADE registration.**
- **Overwriting SSDs** and assuming they're clean.
- **Wiping a BYOD phone fully** when retiring corporate data was enough.
- **No certificates** from disposal vendors, or never reconciling them.
- **Slow reporting of lost devices** because users fear blame.

## Try it

A sales manager's corporate phone was stolen in a taxi; it was locked with a PIN and enrolled. Another employee is leaving and has a personal phone with Outlook and Teams under app protection. What do you do in each case?

Possible answer: stolen phone: lock it and enable lost mode, revoke sessions and require password reset as a precaution, wipe it (data is encrypted and PIN-protected, so the risk is low; record that in the incident), keep its zero-touch registration, assess breach notification (likely not needed if encrypted and locked, but document the reasoning), issue a replacement. Leaver: retire (selective wipe) corporate data from the managed apps, disable the account at the leave time, leave personal data untouched.

## Summary

- Retire removes company data only; wipe erases everything; Autopilot reset reprovisions for reuse; remove zero-touch registration before devices leave the organisation.
- Sanitise media to NIST SP 800-88 clear, purge or destroy; encryption enables cryptographic erase; verify and keep records and vendor certificates.
- Handle lost devices quickly (lock, revoke, wipe, record, assess notification) and run a leaver process tied to HR and inventory.

## Key terms

- **Retire / selective wipe:** Removing only organisational data and management.
- **Wipe:** A full factory reset.
- **Media sanitisation:** Making data on storage unrecoverable.
- **Cryptographic erase:** Sanitising by destroying the encryption keys.
- **Certificate of destruction:** A vendor's record that media were destroyed.
- **Lost mode:** A mobile state that locks and displays a message on a lost device.
