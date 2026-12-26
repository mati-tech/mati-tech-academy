---
title: Snapshots, templates and clones
module: 2
position: 3
minutes: 35
objectives:
  - Use snapshots correctly
  - Create templates and clones
  - Avoid snapshot pitfalls
skills: [hypervisor-vm-management, virtual-storage-networking]
sources:
  - title: "VMware KB: Best practices for using VMware snapshots"
    url: https://knowledge.broadcom.com/external/article?legacyId=1025279
  - title: "QEMU documentation: qcow2 backing files and snapshots"
    url: https://www.qemu.org/docs/master/system/images.html
  - title: "cloud-init documentation"
    url: https://cloudinit.readthedocs.io/
---

## Why this matters

Snapshots let you undo a failed upgrade in seconds; templates let you create a correctly configured server in a minute; clones give developers identical copies of a system. They're some of the most useful features of virtualization, and some of the most misused: snapshots kept for months fill datastores and slow VMs, and cloned VMs with duplicate identities cause network and domain problems. Knowing how they work underneath prevents both.

## How snapshots work

A snapshot freezes the VM's current disk (and optionally memory) state. New writes go to a **delta** (child) file using **copy-on-write**; reads check the newest delta first, then each older layer, down to the base disk. Consequences:

- Creating a snapshot is instant; **deleting** (consolidating) one means merging the delta back, which takes I/O and time.
- Each extra layer can slow reads and writes; deltas grow with every change.
- A snapshot **is not a backup**: it lives on the same storage and depends on the base disk.

## A snapshot chain

The example models a disk of blocks with a chain of copy-on-write snapshots, shows how reads walk the chain and how deltas grow during a week of writes, then consolidates:

```python
import random
random.seed(2)
class Disk:
    def __init__(self, blocks): self.layers = [{"name": "base", "data": {b: f"v0-{b}" for b in range(blocks)}}]
    def snapshot(self, name): self.layers.append({"name": name, "data": {}})
    def write(self, block, value): self.layers[-1]["data"][block] = value                 # copy-on-write into the newest layer
    def read(self, block):
        for depth, layer in enumerate(reversed(self.layers), 1):
            if block in layer["data"]: return layer["data"][block], depth
    def consolidate(self):
        base = self.layers[0]["data"]
        for layer in self.layers[1:]: base.update(layer["data"])
        self.layers = [self.layers[0]]
disk = Disk(blocks=10000)
for day, name in enumerate(["before-patch", "before-app-upgrade", "friday", "monday"], 1):
    disk.snapshot(name)
    for _ in range(600): disk.write(random.randrange(10000), f"day{day}")
print("layers:", [(l["name"], len(l["data"])) for l in disk.layers])
depths = [disk.read(b)[1] for b in range(10000)]
print(f"average layers searched per read: {sum(depths) / len(depths):.2f} (worst {max(depths)})")
print(f"space used by deltas: {sum(len(l['data']) for l in disk.layers[1:]) / 10000:.0%} of the base disk")
before = disk.read(1234)[0]; disk.consolidate()
print("after consolidation:", [(l["name"], len(l["data"])) for l in disk.layers], "| block 1234 unchanged:", disk.read(1234)[0] == before)
```

```text
layers: [('base', 10000), ('before-patch', 585), ('before-app-upgrade', 583), ('friday', 586), ('monday', 584)]
average layers searched per read: 4.45 (worst 5)
space used by deltas: 23% of the base disk
after consolidation: [('base', 10000)] | block 1234 unchanged: True
```

Four snapshots in four days added deltas worth almost a quarter of the disk, and most reads search through all the layers before reaching the base (4.45 on average). Over months, deltas can grow larger than the disk itself and performance degrades. Consolidation merges everything back into one layer without changing data, but costs I/O. Hence common policies: snapshots only for short-term rollback (hours or days, not weeks), at most a few per VM, and monitoring for old snapshots.

## Templates and clones

- A **template** is a "golden image": a VM installed, patched and generalised, kept read-only for creating new VMs.
- **Generalise** before templating so clones get unique identities: Windows Sysprep (new SID), Linux: remove SSH host keys, machine-id, persistent network rules; use **cloud-init** (Linux) or similar to set hostname, users, keys and network at first boot.
- **Full clones** copy the whole disk (independent); **linked clones** share the template's disk as a read-only base with a delta (fast and space-saving, but depend on the template, like snapshots).
- Rebuild templates regularly (automate with Packer) so new VMs don't start months behind on patches.

## Common mistakes

- **Using snapshots as backups.**
- **Keeping snapshots for weeks**, filling storage and slowing VMs.
- **Snapshots of databases without quiescing** (application-inconsistent state).
- **Cloning without generalising**, creating duplicate SIDs, MACs, hostnames or SSH keys.
- **Stale templates** missing months of patches.

## Try it

Before upgrading a production database server, an admin takes a VM snapshot. The upgrade succeeds. What should happen next, and what would have been the right safety net besides the snapshot?

Possible answer: after verifying the upgrade (application tests, monitoring), delete the snapshot within hours or a day so the delta is consolidated before it grows. The real safety net is a recent, tested backup (application-consistent, for example a database dump or a backup tool's quiesced image) stored separately; the snapshot is only a quick rollback option and depends on the same storage. For databases, quiesce the application (or use the database's own backup) so the snapshot is consistent.

## Summary

- Snapshots use copy-on-write deltas: instant to create, costly to keep and consolidate; they're not backups.
- Keep snapshots short-lived and few; quiesce applications for consistency.
- Templates are generalised golden images; clones (full or linked) create VMs quickly; generalise to avoid duplicate identities and rebuild templates regularly.

## Key terms

- **Snapshot:** A point-in-time state of a VM's disks (and optionally memory).
- **Copy-on-write:** Writing changes to a new layer while keeping the original.
- **Consolidation:** Merging snapshot deltas back into the base disk.
- **Template:** A generalised VM image used to create new VMs.
- **Linked clone:** A clone sharing a read-only base disk with its template.
