---
title: Object storage
module: 2
position: 2
minutes: 30
objectives:
  - Describe buckets, objects and metadata
  - Use S3-compatible APIs and lifecycle rules
  - Plan durability, versioning and immutability
skills: [storage-systems]
sources:
  - title: "Amazon S3 documentation: Object Lock"
    url: https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html
  - title: "MinIO documentation"
    url: https://min.io/docs/minio/linux/index.html
  - title: "Yandex Object Storage documentation"
    url: https://yandex.cloud/en/docs/storage/
---

## Why this matters

Object storage has become the default place for backups, archives, media, logs, data lakes and application files. It scales to petabytes, costs little per gigabyte, is reachable over HTTP from anywhere, and offers features (versioning, lifecycle rules, immutability) that are central to modern backup strategies.

## The model

- **Buckets** contain **objects**; each object has a **key** (like `backups/2026/12/23/db.dump`), the data, and **metadata** (content type, custom tags).
- There are no real directories: "folders" are key prefixes.
- Objects are written and read **whole** over HTTP (PUT, GET, DELETE, multipart upload for large files); you don't update a few bytes in place.
- The **S3 API** is the de facto standard: AWS S3, MinIO, Ceph RGW, Yandex Object Storage, VK Cloud, Selectel, Cloudflare R2, Backblaze B2 and others are S3-compatible, so tools like `aws s3`, `rclone`, restic and backup software work with all of them.

## Durability and storage classes

Providers replicate or erasure-code objects across devices and often availability zones, advertising very high durability (for example 99.999999999% per year). That protects against **hardware loss**, not against **you** (or an attacker) deleting or overwriting objects.

Storage classes trade price per GB against access cost and speed: standard (hot), infrequent access (cold), archive (glacier-like: very cheap, retrieval in minutes to hours, minimum storage periods).

## Versioning, lifecycle and Object Lock

```python
from dataclasses import dataclass, field

@dataclass
class Bucket:                                     # tiny model of S3 versioning and Object Lock semantics
    versioning: bool = False
    lock_days: int = 0
    objects: dict = field(default_factory=dict)   # key -> list of (version, data, day, deleted)
    def put(self, key, data, day):
        vs = self.objects.setdefault(key, [])
        if not self.versioning: vs.clear()
        vs.append((len(vs) + 1, data, day, False))
    def delete(self, key, day, version=None):
        vs = self.objects.get(key, [])
        if version is None:                       # simple delete: adds a delete marker if versioned
            if self.versioning: vs.append((len(vs) + 1, None, day, True))
            else: vs.clear()
            return "ok"
        v = next(x for x in vs if x[0] == version)
        if self.lock_days and day < v[2] + self.lock_days:
            return f"denied: version {version} locked until day {v[2] + self.lock_days}"
        vs.remove(v); return "ok"
    def latest(self, key):
        vs = self.objects.get(key, [])
        return None if not vs or vs[-1][3] else vs[-1][1]

for label, b in [("plain bucket", Bucket()), ("versioned + 30-day lock", Bucket(versioning=True, lock_days=30))]:
    b.put("db.dump", "good backup", day=1)
    b.put("db.dump", "ENCRYPTED BY RANSOMWARE", day=5)        # attacker overwrites...
    b.delete("db.dump", day=5)                                 # ...then deletes
    attempts = [b.delete("db.dump", day=6, version=v) for v in (1,)] if b.versioning else []
    versions = [(v, d) for v, d, _, dm in b.objects.get("db.dump", []) if not dm]
    print(f"{label}: latest={b.latest('db.dump')!r}, recoverable versions={versions}, purge attempt={attempts}")
```

```text
plain bucket: latest=None, recoverable versions=[], purge attempt=[]
versioned + 30-day lock: latest=None, recoverable versions=[(1, 'good backup'), (2, 'ENCRYPTED BY RANSOMWARE')], purge attempt=['denied: version 1 locked until day 31']
```

- **Versioning** keeps old versions when objects are overwritten or deleted (a delete just adds a marker).
- **Object Lock** (WORM: write once, read many) prevents versions from being deleted or overwritten until a retention date, even by administrators in **compliance mode** (governance mode allows privileged bypass). This is the basis of immutable backups (lesson 4.3).
- **Lifecycle rules** move objects to colder classes or delete them after a time (for example: noncurrent versions expire after 90 days, objects move to archive after 30 days).

## Security

- Buckets **private by default**; public access blocked at account level unless deliberately needed.
- Least-privilege access keys or roles per application; separate credentials for backup writing versus deletion.
- Encryption at rest (provider-managed or customer keys) and TLS in transit.
- Access logs and alerts for unusual deletes.

## Common mistakes

- **Public buckets** leaking data (a classic breach cause).
- **No versioning** on backup buckets.
- **Backup credentials that can delete** everything.
- **Ignoring retrieval costs and minimum durations** in archive classes.
- **Assuming durability equals backup.**

## Try it

Design a bucket configuration for nightly database backups that must be kept 35 days and protected from ransomware.

Possible answer: a dedicated bucket in a separate account/project with versioning on and Object Lock in compliance mode with a 35-day default retention; the backup job's credentials may only write (PutObject) to that bucket; lifecycle rules expire noncurrent versions after retention and move monthly copies to an archive class if kept longer; server-side encryption; public access blocked; alerts on delete attempts and failed backups; and a different administrator group controls the bucket policy.

## Summary

- Object storage holds objects with keys and metadata in buckets, accessed over the S3 API; it's cheap, scalable and durable.
- Durability protects against hardware loss, not deletion; versioning, Object Lock and lifecycle rules provide history and immutability.
- Keep buckets private, credentials minimal and deletions monitored.

## Key terms

- **Object storage:** Storage of whole objects with keys and metadata over an HTTP API.
- **Bucket / key:** Container / unique object name.
- **S3 API:** The widely adopted object storage interface.
- **Versioning:** Keeping previous object versions.
- **Object Lock (WORM):** Preventing deletion or modification until a retention date.
- **Lifecycle rule:** Automatic transition or expiry of objects.
