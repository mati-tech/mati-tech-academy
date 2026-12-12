---
title: Object, block and file storage
module: 3
position: 1
minutes: 30
objectives:
  - Compare object, block and file storage
  - Use object storage buckets from the command line
  - Keep buckets private and share files safely with pre-signed URLs
  - Use storage classes and lifecycle rules to control cost
skills: [cloud-compute-storage]
sources:
  - title: "Amazon S3 User Guide"
    url: https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html
  - title: "Amazon S3: Blocking public access"
    url: https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html
  - title: "AWS CLI: s3 commands"
    url: https://docs.aws.amazon.com/cli/latest/reference/s3/
---

## Why this matters

Every app stores something: uploads, backups, logs, database files, static websites. Clouds offer three kinds of storage, each good at different things. Object storage in particular is one of the most used cloud services, and a misconfigured public bucket is one of the most common causes of data leaks.

## Three kinds of storage

| | Object storage | Block storage | File storage |
| --- | --- | --- | --- |
| What it is | Objects (files + metadata) in buckets, accessed by HTTP API | Virtual disks attached to one VM | Shared network file system |
| Examples | Amazon S3, Azure Blob Storage, Google Cloud Storage, S3-compatible services | Amazon EBS, Azure Managed Disks | Amazon EFS, Azure Files, Google Filestore |
| Access | Over the network with URLs and SDKs | As a disk (`/dev/xvdf`) formatted with a file system | Mounted by many machines (NFS/SMB) |
| Scale | Practically unlimited | Up to a size you choose | Grows as needed |
| Good for | Uploads, media, backups, logs, static sites, data lakes | OS disks, databases on VMs | Shared files between servers, legacy apps |

Object storage is designed for very high **durability**: Amazon S3 is designed for 99.999999999% ("eleven nines") durability of objects in a year, by storing copies across several AZs. Durability isn't backup, though: if **you** delete or overwrite an object, it's gone unless versioning is on (lesson 3.3).

## Using object storage from the CLI

Bucket names are global at many providers, so choose a unique one:

```bash
aws s3 mb s3://mati-course-demo-2026          # make a bucket
aws s3 cp report.pdf s3://mati-course-demo-2026/reports/
aws s3 ls s3://mati-course-demo-2026/reports/
aws s3 sync ./site s3://mati-course-demo-2026/site/ --delete
aws s3 rm s3://mati-course-demo-2026/reports/report.pdf
```

There are no real folders: `reports/report.pdf` is simply the object's **key**; the console shows prefixes as folders. `sync` copies only changed files (and `--delete` removes files that no longer exist locally, so use it carefully).

## Keep buckets private

- Keep **Block Public Access** turned on (it's on by default for new S3 buckets).
- Give applications access through **IAM roles** (lesson 5.1), not public settings.
- To share one file temporarily, create a **pre-signed URL** that expires:

```bash
aws s3 presign s3://mati-course-demo-2026/reports/report.pdf --expires-in 3600
```

- For public websites, put a CDN (lesson 4.2) in front of a private bucket rather than making the bucket itself public.
- Data is encrypted at rest by default at major providers; decide whether you need your own keys (KMS) for compliance.

## Storage classes and lifecycle rules

Object storage offers **classes** with different prices: frequently accessed (standard), infrequent access (cheaper storage, a fee to read), and archive (very cheap, retrieval takes minutes to hours). **Lifecycle rules** move or delete objects automatically, for example: "move logs to infrequent access after 30 days, to archive after 90, delete after 365." This can cut storage bills dramatically.

## Block storage notes

Block volumes live in one AZ and attach to a VM in that AZ. Protect them with **snapshots** (point-in-time copies stored durably), which you can also use to create new volumes, even in other regions.

## Common mistakes

- **Public buckets** with private data.
- **Treating durability as backup** without versioning or copies.
- **Keeping everything in the most expensive class** forever.
- **Storing uploads on a VM's disk** in a scaled app.

## Try it

1. Create a bucket, upload two files with the CLI, list them, create a pre-signed URL for one that expires in 10 minutes, and open it in a private browser window. Then delete the bucket (`aws s3 rb s3://NAME --force`).
2. Which storage would you choose for: (a) a PostgreSQL database on a VM, (b) user profile photos for a scaled web app, (c) a folder of documents shared by five Windows servers?

Possible answers: 1. The pre-signed URL downloads the file until it expires, then returns an "access denied / request has expired" error. 2. (a) Block storage; (b) object storage, served through a CDN; (c) file storage (SMB, such as Amazon FSx for Windows or Azure Files).

## Summary

- Object storage for files at any scale over HTTP; block storage for VM disks; file storage for shared file systems.
- Use the CLI (`mb`, `cp`, `ls`, `sync`, `rm`, `presign`); keys look like paths but there are no folders.
- Keep buckets private; share with pre-signed URLs or a CDN; access via IAM roles.
- Save money with storage classes and lifecycle rules; protect block volumes with snapshots.

## Key terms

- **Bucket:** A container for objects in object storage.
- **Object key:** The unique name of an object in a bucket.
- **Durability:** The probability that stored data is not lost.
- **Pre-signed URL:** A temporary, signed link granting access to one object.
- **Lifecycle rule:** An automatic rule to change storage class or delete objects.
- **Snapshot:** A point-in-time copy of a block volume.
