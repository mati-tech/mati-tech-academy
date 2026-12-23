---
title: Filesystems, volumes and snapshots
module: 2
position: 3
minutes: 35
objectives:
  - Use LVM, ZFS and modern filesystems
  - Explain copy-on-write snapshots
  - Know what snapshots do not protect against
skills: [storage-systems]
sources:
  - title: "Linux man pages: lvm(8)"
    url: https://man7.org/linux/man-pages/man8/lvm.8.html
  - title: "OpenZFS documentation"
    url: https://openzfs.github.io/openzfs-docs/
  - title: "Btrfs documentation"
    url: https://btrfs.readthedocs.io/
---

## Why this matters

Between the raw disks and your files sit volume managers and filesystems. They decide how easily you can grow storage, whether silent corruption is detected, and whether you can take instant **snapshots** to undo mistakes. Snapshots are one of the most useful tools an administrator has, and one of the most misunderstood.

## Volume management

**LVM** (Linux Logical Volume Manager) pools physical volumes (disks, partitions, RAID devices) into **volume groups**, from which you carve **logical volumes** that can be resized, moved between disks and snapshotted:

```text
pvcreate /dev/nvme1n1 /dev/nvme2n1          # physical volumes
vgcreate data /dev/nvme1n1 /dev/nvme2n1     # volume group
lvcreate -n pg -L 500G data                 # logical volume
mkfs.xfs /dev/data/pg && mount /dev/data/pg /var/lib/postgresql
lvextend -r -L +200G /dev/data/pg           # grow volume and filesystem online
```

Windows has Storage Spaces and dynamic volumes; cloud block volumes can be resized online too.

## Filesystems

| Filesystem | Strengths | Notes |
|---|---|---|
| **ext4** | Mature, simple, default on many distributions | No data checksums, snapshots via LVM |
| **XFS** | Scales well for large files and parallel I/O | Default on RHEL; can grow, not shrink |
| **ZFS** | Integrated RAID (RAIDZ), checksums on all data, copy-on-write snapshots, compression, send/receive replication | Memory-hungry; licence keeps it out of the Linux kernel (used via OpenZFS, TrueNAS, Proxmox) |
| **Btrfs** | Checksums, snapshots, subvolumes, compression | Avoid its RAID 5/6 for important data |
| **NTFS / ReFS** | Windows; ReFS adds integrity streams and resilience | Volume Shadow Copy for snapshots |

**Checksumming** filesystems (ZFS, Btrfs, ReFS with integrity) detect silent corruption, and with redundancy, repair it. Schedule regular **scrubs** that read and verify all data.

## Copy-on-write snapshots

A **snapshot** captures a volume or filesystem at a moment, almost instantly. Copy-on-write (CoW) systems don't copy data at snapshot time; they keep the old blocks when data later changes, so a snapshot initially uses almost no space and grows as the live data diverges.

The same idea at file level: tools like rsnapshot use **hard links**, so unchanged files are shared between snapshots and only changed files take new space:

```bash
# file: snapshots.sh
set -e
mkdir -p live snaps
for i in $(seq 1 50); do head -c 200000 /dev/urandom > live/doc$i.bin; done   # 50 files, about 10 MB
cp -al live snaps/day1                      # "snapshot": hard links, no data copied
rm live/doc7.bin                            # mistakes and changes after the snapshot
head -c 200000 /dev/urandom > live/doc8.bin.new && mv live/doc8.bin.new live/doc8.bin
cp -al live snaps/day2
echo "space used by live only:          $(du -sk live | cut -f1) KiB"
echo "live + 2 snapshots (shared data): $(du -skc live snaps | tail -1 | cut -f1) KiB"
cp snaps/day1/doc7.bin live/ && echo "restored doc7.bin from day1: $(cmp -s snaps/day1/doc7.bin live/doc7.bin && echo identical)"
```

```text
space used by live only:          9608 KiB
live + 2 snapshots (shared data): 10012 KiB
restored doc7.bin from day1: identical
```

Two snapshots of about 10 MB of data cost only about 400 KiB extra: the deleted file and the old version of the changed file, which only the snapshots still reference. The deleted file is restored instantly. (Hard-link snapshots work only when files are replaced rather than modified in place, which is why real CoW snapshots in ZFS, Btrfs, LVM thin pools or storage arrays work at block level.)

## What snapshots don't protect against

- **Loss of the underlying storage**: snapshots live on the same disks or array. If the array dies, burns or is stolen, snapshots go with it.
- **Compromise of the system**: an attacker or ransomware with admin rights can delete snapshots (ransomware routinely runs `vssadmin delete shadows` on Windows).
- **Application consistency**: a snapshot of a running database may capture an inconsistent state unless the database is quiesced or uses its own consistent backup method (lesson 4.2).
- **Long retention**: many snapshots slow some systems and consume space as data changes.

So snapshots are excellent for **fast, frequent, short-term recovery** (hourly for a few days) and as the source for consistent backups, but they're **not backups** by themselves unless replicated to separate, protected storage (ZFS `send`/`receive` to another system, array replication with immutable copies).

## Common mistakes

- **Snapshots as the only backup.**
- **Snapshot schedules without retention limits**, filling the pool.
- **Crash-consistent snapshots of databases** treated as safe backups without testing.
- **No scrubs** on checksumming filesystems.
- **Growing filesystems without monitoring free space** (CoW filesystems behave badly when nearly full).

## Try it

Design a snapshot policy for a ZFS file server holding office documents.

Possible answer: snapshots every hour kept for 48 hours, daily kept for 30 days, weekly kept for 12 weeks (using a tool such as sanoid or zfs-auto-snapshot), exposed to users as "previous versions" via SMB; monthly scrubs with alerts; pool capacity alerts at 75% and 85%; and replication of daily snapshots with `zfs send`/`receive` to a backup server in another room or site, where the replicated snapshots can't be deleted by the file server's administrators, plus an off-site/immutable copy.

## Summary

- LVM and similar volume managers make storage flexible; filesystems differ in scale, checksums and snapshot support.
- Copy-on-write snapshots are instant and space-efficient, ideal for frequent short-term recovery.
- Snapshots share the fate of their storage and admin credentials and may be application-inconsistent: replicate them to protected storage before calling them backups.

## Key terms

- **LVM:** Linux Logical Volume Manager.
- **Logical volume:** A resizable virtual block device from a volume group.
- **Copy-on-write:** Writing changes to new blocks, preserving old ones.
- **Snapshot:** A point-in-time image of a volume or filesystem.
- **Scrub:** Reading all data to verify checksums and repair errors.
- **Crash-consistent:** A state like after a sudden power loss, not necessarily application-consistent.
