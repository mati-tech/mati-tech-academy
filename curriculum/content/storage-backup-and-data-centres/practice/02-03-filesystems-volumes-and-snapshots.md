---
title: Snapshots and object storage lab
kind: homework
submit: [link, text]
points: 15
minutes: 240
---

## Task

In a virtual machine or home lab:

1. Create a ZFS pool (or Btrfs/LVM thin pool) on virtual disks, enable compression, and configure automatic hourly and daily snapshots with retention.
2. Simulate mistakes (delete and overwrite files) and restore from snapshots; record how much space snapshots consume over a week of changes.
3. Run MinIO (or use a cloud S3-compatible bucket) with versioning and Object Lock; show that a locked version can't be deleted before its retention date.
4. Configure a lifecycle rule for noncurrent versions.
5. Explain what each mechanism protects against and what it doesn't.

## What to hand in

A link to your configuration and scripts, and a text answer with screenshots or command output.

## How it's graded

| Criterion | Points |
| --- | --- |
| Pool, compression and snapshot schedule | 4 |
| Restores and space measurements | 3 |
| Versioning and Object Lock demonstration | 5 |
| Lifecycle rule and explanation | 3 |
