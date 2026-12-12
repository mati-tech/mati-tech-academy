---
title: Storage devices
module: 1
position: 3
minutes: 30
objectives:
  - Compare HDDs, SATA SSDs and NVMe SSDs
  - Choose drives by interface, form factor, capacity and endurance
  - Partition and format drives with GPT and suitable file systems
  - Explain RAID levels and why RAID isn't a backup
skills: [pc-hardware-components]
sources:
  - title: "Microsoft Learn: Disk Management"
    url: https://learn.microsoft.com/en-us/windows-server/storage/disk-management/overview-of-disk-management
  - title: "NVM Express: About NVMe"
    url: https://nvmexpress.org/
  - title: "Arch Wiki: Solid state drive"
    url: https://wiki.archlinux.org/title/Solid_state_drive
---

## Why this matters

Storage is where users' work lives and the component most likely to make a computer slow or lose data. Choosing the right drive, installing it correctly and knowing its health are everyday support tasks.

## Drive types

| Type | Interface | Typical sequential speed | Notes |
| --- | --- | --- | --- |
| **HDD** (hard disk) | SATA | 100–250 MB/s; slow random access | Cheap per TB; moving parts; good for bulk storage and backups |
| **SATA SSD** (2.5") | SATA | ~550 MB/s | Big upgrade over HDD; fits old laptops and desktops |
| **NVMe SSD** (M.2) | PCIe 3.0/4.0/5.0 | ~3,500 / ~7,000 / ~12,000+ MB/s | Fastest; needs an M.2 slot supporting NVMe |
| **M.2 SATA SSD** | SATA in an M.2 slot | ~550 MB/s | Looks like NVMe; check the slot supports SATA |

The biggest everyday difference is **random access** (opening many small files at boot): SSDs are around 100 times faster than HDDs there, which is why an SSD upgrade transforms an old PC.

**M.2 sizes:** the number gives width and length in mm, for example 2280 (22 × 80 mm, the common desktop/laptop size), 2242, 2230 (small, used in some laptops and handheld devices).

## Choosing a drive

- **Capacity:** 500 GB minimum for Windows and apps today; 1 TB comfortable.
- **Endurance:** TBW (terabytes written) rating; consumer drives are fine for normal use.
- **DRAM cache / HMB:** drives with a DRAM cache stay faster under sustained load.
- **Reliable brands** and warranty; avoid unknown cheap drives for important data.
- For laptops, check the slot (M.2 length, NVMe vs SATA) and whether there's a second slot.

## Partitions and file systems

Before use, a drive needs a **partition table** and **file systems**:

- **GPT** (modern; required for UEFI boot; large drives) vs **MBR** (legacy; 2 TB limit, BIOS boot).
- **File systems:** **NTFS** (Windows), **ext4** or **Btrfs/XFS** (Linux), **APFS** (macOS), **exFAT** (USB drives shared between systems; no 4 GB file limit), FAT32 (old devices; 4 GB file limit).

Windows: **Disk Management** (`diskmgmt.msc`) or `diskpart`; Linux: `lsblk`, `fdisk`/`parted`, `mkfs`:

```bash
lsblk -o NAME,SIZE,TYPE,FSTYPE,MOUNTPOINT,MODEL
sudo smartctl -a /dev/nvme0     # drive health (smartmontools)
```

## Drive health

Drives report **S.M.A.R.T.** data: reallocated sectors, pending sectors, wear level, temperature, errors. Tools: CrystalDiskInfo (Windows), `smartctl` (Linux/macOS), manufacturers' utilities. Warning signs: rising reallocated/pending sectors on HDDs, low "percentage used remaining" on SSDs, clicking noises, slow access and file errors. **Back up immediately** when a drive shows problems.

## RAID

RAID combines drives:

| Level | How | Survives | Capacity |
| --- | --- | --- | --- |
| RAID 0 | Striping | No drive failure (any loss = all data lost) | 100% |
| RAID 1 | Mirroring | One drive of two | 50% |
| RAID 5 | Striping with parity | One drive | (n−1)/n |
| RAID 6 | Double parity | Two drives | (n−2)/n |
| RAID 10 | Mirrored stripes | One per mirror | 50% |

RAID protects against **drive failure** and improves availability, but **RAID is not a backup**: deletion, ransomware, corruption and theft affect all drives at once. Keep separate backups (module 5).

## Common mistakes

- **Buying an NVMe drive for a slot that only supports SATA** (or the wrong M.2 length).
- **Ignoring S.M.A.R.T. warnings** until the drive dies.
- **exFAT or FAT32 for system drives**, or FAT32 for files over 4 GB.
- **Treating RAID as backup.**

## Try it

1. A user wants to copy a 6 GB video to a USB stick formatted FAT32 and gets an error. Why, and what do you do?
2. Choose storage for: (a) a 2015 laptop with a 2.5" HDD; (b) a new office desktop; (c) a small office file server.

Possible answers: 1. FAT32 can't hold files larger than 4 GB; reformat the stick as exFAT (after copying off existing files) if it must work on Windows and macOS, or NTFS for Windows only. 2. (a) A 2.5" SATA SSD (500 GB–1 TB), cloning the old drive; (b) a 1 TB NVMe SSD (PCIe 4.0 is plenty); (c) two or more drives in RAID 1 or RAID 6 (NAS-rated HDDs for capacity, or SSDs for speed), plus separate backups.

## Summary

- HDDs are cheap and slow; SATA SSDs are a big upgrade; NVMe SSDs are fastest; check interface and M.2 size.
- Use GPT and suitable file systems (NTFS, ext4, exFAT for portable drives).
- Watch S.M.A.R.T. health and back up at the first warning.
- RAID improves availability, but isn't a backup.

## Key terms

- **NVMe:** A fast storage protocol over PCIe.
- **M.2:** A small form factor slot for SSDs and other cards.
- **GPT / MBR:** Modern / legacy partition table formats.
- **File system:** How data is organised on a partition.
- **S.M.A.R.T.:** Drive self-monitoring health data.
- **RAID:** Combining drives for performance or redundancy.
