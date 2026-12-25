---
title: How file systems store data
module: 2
position: 1
minutes: 40
objectives:
  - Explain inodes, directories and allocation
  - Compare ext4, NTFS and FAT
  - Inspect file system structures
skills: [forensic-artefact-analysis]
sources:
  - title: "Brian Carrier: File System Forensic Analysis"
    url: https://www.oreilly.com/library/view/file-system-forensic/0321268172/
  - title: "Linux kernel documentation: ext4 data structures and algorithms"
    url: https://www.kernel.org/doc/html/latest/filesystems/ext4/index.html
  - title: "The Sleuth Kit documentation"
    url: https://www.sleuthkit.org/sleuthkit/docs.php
---

## Why this matters

Almost every forensic finding on a disk comes from understanding how its file system works: where file names live, where content lives, what happens on deletion, and which timestamps get updated when. Tools like Autopsy and The Sleuth Kit present this automatically, but an examiner must be able to explain, and sometimes verify by hand, what the tool reports. If you can't explain how you know a file existed and when, your finding won't survive scrutiny.

## The building blocks

Most file systems separate three things:

- **Names**: directory entries map a file name to a metadata record.
- **Metadata**: an **inode** (ext4), **MFT record** (NTFS) or **directory entry** (FAT) holds size, owner, permissions, timestamps and the location of the content.
- **Content**: data stored in **blocks** or **clusters** (often 4 KiB); an **allocation bitmap** (or FAT table) marks which are in use.

Because these are separate, deleting a file usually removes the name link and marks the metadata and blocks free, but the **content often stays** until overwritten (lesson 2.2). The unused end of a file's last block is **slack space**, which can hold leftovers of older data.

| | ext4 (Linux) | NTFS (Windows) | FAT32 / exFAT (USB, cameras) |
|---|---|---|---|
| Metadata | Inodes in inode tables | MFT records (1 KiB each) | Directory entries |
| Content location | Extents (start block + length) | Data runs; small files inside the MFT record (resident) | Cluster chains in the FAT |
| Timestamps | atime, mtime, ctime, crtime (birth), nanoseconds | Two sets ($STANDARD_INFORMATION and $FILE_NAME), 100 ns | Created, modified (2 s resolution), accessed (date only) |
| Journal | Yes (jbd2) | $LogFile, plus the $UsnJrnl change journal | No |
| Extras | Extended attributes | Alternate data streams, $Recycle.Bin, volume shadow copies | Simple, little history |

## Inspecting ext4 by hand

The example builds a small ext4 image, reads the **superblock** directly from the raw bytes, then uses `debugfs` (a read-only inspection tool when run without `-w`) to follow a file from its name to its inode to the block holding its content, and reads that block straight from the image:

```python
import os, subprocess, tempfile, struct, re
d = tempfile.mkdtemp(); os.makedirs(f"{d}/src/home/ana")
open(f"{d}/src/home/ana/salary_review.txt", "w").write("Confidential: 2027 salary review notes\n")
img = f"{d}/disk.img"
subprocess.run(["truncate", "-s", "32M", img], check=True)
subprocess.run(["mkfs.ext4", "-q", "-F", "-L", "LAPTOP_HOME", "-d", f"{d}/src", img], check=True)

with open(img, "rb") as f:
    f.seek(1024); sb = f.read(1024)                       # the superblock starts at byte 1024
inodes, blocks = struct.unpack_from("<II", sb, 0)
log_block_size, = struct.unpack_from("<I", sb, 24)
magic, = struct.unpack_from("<H", sb, 56)
label = sb[120:136].rstrip(b"\0").decode()
block_size = 1024 << log_block_size
print(f"superblock magic 0x{magic:04X} (ext2/3/4 = 0xEF53), label '{label}', block size {block_size}, "
      f"{blocks} blocks, {inodes} inodes")

dbg = lambda c: subprocess.run(["debugfs", "-R", c, img], capture_output=True, text=True).stdout
entry = [l for l in dbg("ls -l /home/ana").splitlines() if l.strip()][-1].split()
inode_no = entry[0]
print(f"directory entry: name {entry[-1]!r} -> inode {inode_no}")
stat = dbg(f"stat <{inode_no}>")
size = re.search(r"Size: (\d+)", stat).group(1)
extent_block = int(re.search(r"\(0\):(\d+)", stat).group(1))
print(f"inode {inode_no}: size {size} bytes, content in block {extent_block}")
with open(img, "rb") as f:
    f.seek(extent_block * block_size); print("raw block contents:", f.read(int(size)))
```

```text
superblock magic 0xEF53 (ext2/3/4 = 0xEF53), label 'LAPTOP_HOME', block size 4096, 8192 blocks, 8192 inodes
directory entry: name 'salary_review.txt' -> inode 14
inode 14: size 39 bytes, content in block 1551
raw block contents: b'Confidential: 2027 salary review notes\n'
```

This is exactly what forensic tools do internally: parse the superblock, walk directories to inodes, follow extents to content. The Sleuth Kit commands `fsstat`, `fls` (list names, including deleted), `istat` (show metadata) and `icat` (extract content by inode) map directly to these steps and work across ext4, NTFS, FAT, HFS+ and APFS.

## Partitions and volumes

Before the file system there's usually a partition table: **MBR** (older, up to 2 TiB, 4 primary partitions) or **GPT** (modern). Check for unpartitioned space and hidden partitions (`mmls` in The Sleuth Kit). Logical volume managers (LVM), RAID and encryption layers (BitLocker, LUKS, FileVault, APFS encryption) sit between partitions and file systems and must be handled first.

## Common mistakes

- **Relying only on the tool's view** without understanding the structures.
- **Ignoring unallocated space and slack.**
- **Forgetting NTFS's two timestamp sets**, which help detect manipulation.
- **Missing hidden or unpartitioned areas.**
- **Assuming all file systems behave alike** on deletion.

## Try it

An NTFS volume holds a 600-byte text file and a 5 MB video. Where is each file's content likely stored, and why does it matter?

Possible answer: the 600-byte file is probably **resident**, stored inside its 1 KiB MFT record; the video is **non-resident**, in clusters listed by data runs. It matters for recovery: when the small file is deleted, its content survives in the MFT record until the record is reused (often recoverable even if clusters are overwritten), while the video's clusters may be reallocated to new files.

## Summary

- File systems separate names (directory entries), metadata (inodes, MFT records) and content (blocks, clusters, tracked by allocation structures).
- ext4, NTFS and FAT differ in metadata, timestamps, journals and extras, which changes what evidence survives.
- Examiners follow structures from superblock to directory to inode to content, using tools like The Sleuth Kit and understanding what they report.

## Key terms

- **Inode:** ext4's metadata record for a file.
- **MFT (Master File Table):** NTFS's table of file records.
- **Extent / data run:** A contiguous range of blocks or clusters holding content.
- **Allocation bitmap:** Structure marking blocks in use.
- **Slack space:** Unused bytes at the end of a file's last block.
- **Superblock:** ext4 structure describing the whole file system.
