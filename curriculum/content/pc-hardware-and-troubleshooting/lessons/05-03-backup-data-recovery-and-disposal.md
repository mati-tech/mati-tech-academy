---
title: Backup, data recovery and disposal
module: 5
position: 3
minutes: 25
objectives:
  - Design backups using the 3-2-1 rule
  - Choose appropriate data recovery approaches
  - Wipe and dispose of storage and devices securely
skills: [desktop-support, hardware-troubleshooting]
sources:
  - title: "NIST SP 800-88 Rev. 1: Guidelines for Media Sanitization"
    url: https://csrc.nist.gov/pubs/sp/800/88/r1/final
  - title: "Microsoft Support: Back up your Windows PC"
    url: https://support.microsoft.com/en-us/windows/back-up-your-windows-pc-87a81f8a-78fa-456e-b521-ac0560e32338
  - title: "CISA: Data backup options"
    url: https://www.cisa.gov/sites/default/files/publications/data_backup_options.pdf
---

## Why this matters

Drives fail, laptops are stolen, ransomware encrypts, and people delete the wrong folder. Backups are the only reliable fix. At the end of a device's life, its data must be destroyed so it doesn't leak to the next owner.

## The 3-2-1 rule

Keep **3** copies of data, on **2** different types of media, with **1** copy off-site. Modern guidance adds: **1 immutable or offline** copy (ransomware can't encrypt it) and **0** errors after test restores (3-2-1-1-0).

| Backup type | What it copies | Restore needs |
| --- | --- | --- |
| **Full** | Everything | That one backup |
| **Incremental** | Changes since the last backup of any kind | Last full + every incremental since |
| **Differential** | Changes since the last full | Last full + latest differential |
| **Image** | The whole disk including OS | Bare-metal restore of the PC |
| **Sync (OneDrive, Google Drive)** | Live copy of files | Not a true backup alone: deletions and encryption sync too (version history helps) |

Windows tools: File History, Windows Backup to OneDrive, system images; macOS **Time Machine**; business tools back up endpoints and Microsoft 365 centrally. Decide the **RPO** (how much data you can lose) and **RTO** (how long restoring may take).

**Test restores regularly.** An untested backup is a hope, not a backup.

## Data recovery

- **Deleted files:** Recycle Bin, OneDrive/SharePoint recycle bins, File History/previous versions, Windows File Recovery or PhotoRec. Stop using the drive to avoid overwriting.
- **SSDs with TRIM** erase deleted blocks quickly, so recovery is often impossible.
- **Logical corruption:** `chkdsk`, TestDisk to rebuild partitions; work on a **clone or image** of the drive, not the original.
- **Physical failure** (clicking, not detected): stop powering it and send to a professional recovery lab with a clean room; it's expensive, which is why backups matter.

## Secure disposal

Follow **NIST SP 800-88** levels:

| Method | How | Notes |
| --- | --- | --- |
| **Clear** | Overwrite data (one pass is enough on modern HDDs) | Reuse inside the organisation |
| **Purge** | ATA/NVMe **Secure Erase** or **crypto-erase** (destroy the encryption key; BitLocker-encrypted drives make this easy) | Reuse or resale; the right method for SSDs |
| **Destroy** | Shred, disintegrate, drill, degauss (HDDs/tape only) | Highly sensitive data, failed drives |

Also: remove devices from management (Intune, Apple Business Manager) and Find My / activation lock, factory-reset phones (encrypted by default, so the reset is a crypto-erase), record serial numbers, keep **certificates of destruction** from recycling vendors, and dispose of batteries and e-waste per local law (WEEE in the EU).

## Common mistakes

- **Treating OneDrive sync as the only backup.**
- **Backups on a drive always connected** to the PC, encrypted along with everything else by ransomware.
- **"Deleting files" or quick-formatting** before giving away a PC.
- **Running recovery tools on the failing original drive.**

## Try it

1. Design a backup plan for a 10-person office with a file share and laptops.
2. Your company is selling 50 old laptops with SSDs. How do you sanitise them?

Possible answers: 1. Daily automated backup of the file share and laptops' user data (or OneDrive with version history plus a Microsoft 365 backup service), a local NAS copy and an off-site/cloud copy with immutability, retention of 30–90 days, quarterly test restores, documented RPO/RTO. 2. Use the manufacturer's NVMe/ATA Secure Erase or sanitize command (or crypto-erase if BitLocker was on), verify, remove from Intune/Autopilot, record serial numbers and keep a sanitisation log; destroy drives that fail to erase.

## Summary

- Follow 3-2-1 (plus offline/immutable copy), choose full/incremental/differential/image, set RPO and RTO, and test restores.
- Recover deleted files quickly, work on clones, and send physically failed drives to professionals.
- Sanitise by clear, purge (secure/crypto erase for SSDs) or destroy, and document disposal.

## Key terms

- **3-2-1 rule:** Three copies, two media, one off-site.
- **Incremental / differential backup:** Copies of changes since the last backup / last full backup.
- **RPO / RTO:** Acceptable data loss and restore time.
- **Crypto-erase:** Destroying the key so encrypted data is unreadable.
- **NIST SP 800-88:** Standard for media sanitisation.
