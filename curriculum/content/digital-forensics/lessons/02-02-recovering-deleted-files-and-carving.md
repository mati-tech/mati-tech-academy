---
title: Recovering deleted files and carving
module: 2
position: 2
minutes: 40
objectives:
  - Explain what deletion leaves behind
  - Carve files by signature
  - Judge the reliability of recovered data
skills: [forensic-artefact-analysis]
sources:
  - title: "Simson Garfinkel: Carving contiguous and fragmented files with fast object validation"
    url: https://www.sciencedirect.com/science/article/pii/S1742287607000369
  - title: "PhotoRec documentation (CGSecurity)"
    url: https://www.cgsecurity.org/wiki/PhotoRec
  - title: "Gary Kessler: File signatures table"
    url: https://www.garykessler.net/library/file_sigs.html
---

## Why this matters

People delete things they don't want found: the copied customer list, the incriminating message, the malware dropper. But "delete" rarely means "erase". Recovering deleted data is often the turning point in a case, and knowing exactly **how** it was recovered (and how reliable that is) decides whether it can be relied on.

## What deletion leaves behind

- **The recycle bin / trash**: the file was only moved (with a record of its original path and deletion time: `$I` files in Windows' `$Recycle.Bin`, `.trashinfo` in Linux desktops).
- **Directory entries and metadata**: on deletion, ext4 marks the inode free and sets a deletion time, and NTFS marks the MFT record unused; names and metadata often survive until reused.
- **Content**: blocks are marked free but not overwritten until something else needs them.
- **Other copies**: volume shadow copies, backups, cloud sync folders, thumbnails caches, temporary and swap files, email attachments.

Exceptions: SSD TRIM, secure-deletion tools, full-disk encryption with destroyed keys, and file systems that zero metadata (ext4 clears extent pointers in deleted inodes, so recovery relies more on carving and the journal).

## Recovering by metadata and by carving

When metadata still points to content, recovery is reliable (tools like `icat` or Autopsy restore the file with its name and timestamps). When metadata is gone, **file carving** scans raw data for known **headers and footers** (PNG starts with `89 50 4E 47 0D 0A 1A 0A` and ends with `IEND` + CRC; JPEG `FF D8 FF` ... `FF D9`; PDF `%PDF-` ... `%%EOF`) and extracts what lies between.

The example creates a USB image with two confidential files, deletes them (as a user would), checks what the file system still shows, and carves the image back out of the raw bytes:

```python
import os, subprocess, tempfile, hashlib, io, random
from PIL import Image
random.seed(7)
d = tempfile.mkdtemp(); os.makedirs(f"{d}/src/secret")
im = Image.new("RGB", (160, 120))
im.putdata([(random.randrange(256), 90, 160) for _ in range(160 * 120)])
buf = io.BytesIO(); im.save(buf, "PNG"); png = buf.getvalue()
open(f"{d}/src/secret/blueprint.png", "wb").write(png)
open(f"{d}/src/secret/clients.txt", "w").write("ACME Ltd, contract 120000\nGlobex, contract 87000\n")
dev = f"{d}/usb.img"
subprocess.run(["truncate", "-s", "16M", dev], check=True)
subprocess.run(["mkfs.ext4", "-q", "-F", "-d", f"{d}/src", dev], check=True)
dbg = lambda c, w=False: subprocess.run(["debugfs"] + (["-w"] if w else []) + ["-R", c, dev], capture_output=True, text=True).stdout
original_sha = hashlib.sha256(png).hexdigest()

dbg("rm /secret/blueprint.png", True); dbg("rm /secret/clients.txt", True)      # the user deletes both files
visible = [l.split()[-1] for l in dbg("ls -l /secret").splitlines() if l.strip()]
print("visible in /secret after deletion:", visible)
import re
print("deleted names still in the directory block:", re.findall(r"<(\d+)> \(\d+\) (\S+)", dbg("ls -d /secret")))
stat = dbg("stat <13>")
print("inode 13 deletion time recorded:", "dtime" in stat)

raw = open(dev, "rb").read()                                                    # carving ignores the file system
start = raw.find(b"\x89PNG\r\n\x1a\n"); end = raw.find(b"IEND", start) + 8      # IEND chunk + 4-byte CRC
carved = raw[start:end]
print(f"PNG header found at byte {start} (block {start // 4096}), carved {len(carved)} bytes")
print("carved file identical to original:", hashlib.sha256(carved).hexdigest() == original_sha)
Image.open(io.BytesIO(carved)).verify(); print("carved PNG validates: True")
pos = raw.find(b"ACME Ltd"); print("text fragment found at byte", pos, "->", raw[pos:pos + 49].decode().splitlines())
```

```text
visible in /secret after deletion: ['.', '..']
deleted names still in the directory block: [('13', 'blueprint.png'), ('14', 'clients.txt')]
inode 13 deletion time recorded: True
PNG header found at byte 5292032 (block 1292), carved 26462 bytes
carved file identical to original: True
carved PNG validates: True
text fragment found at byte 5320704 -> ['ACME Ltd, contract 120000', 'Globex, contract 87000']
```

The names survive in the directory block (with their old inode numbers 13 and 14), the inode recorded a deletion time, and the content was intact in unallocated space: carving recovered a file identical to the original (proved by its hash). Real tools: PhotoRec, Scalpel, Foremost, bulk_extractor (for emails, URLs and card numbers in raw data), and Autopsy's carving module.

## How reliable is recovered data?

- **Metadata-based recovery** with intact pointers: high confidence; names and timestamps may be available.
- **Carving contiguous files with validation** (the PNG validated and its structure is checked): good confidence in content, but **no name, path or timestamps**, so you can't say who created it or when from the file alone.
- **Fragmented files** may be carved wrongly (mixed parts of different files); validate structure and review visually.
- **Partial overwrites** leave fragments: report them as fragments.
- Always state the method, location (byte offset) and limitations in the report.

## Common mistakes

- **Writing recovered files to the evidence drive.**
- **Claiming authorship or dates for carved files** without other evidence.
- **Ignoring false positives** from carving (random bytes matching headers).
- **Forgetting other copies** (shadow copies, cloud, thumbnails).
- **Assuming nothing is recoverable** from SSDs without checking.

## Try it

You carved 40 JPEG images from unallocated space on a suspect's laptop. One appears to show a confidential product prototype. What can and can't you conclude, and what would strengthen the finding?

Possible answer: you can say an image with that content existed on the disk at some point (location and hash documented). You can't say from carving alone when it was created, by whom, from where, or whether the user ever viewed it. Strengthen with: EXIF metadata inside the JPEG (camera, date: lesson 2.3), thumbnail caches or recent-file artefacts showing it was opened, browser or email records of where it came from, file system journal or shadow copies with its original name, and correlation with the timeline.

## Summary

- Deletion usually removes links, not data: names, metadata and content often survive until overwritten, plus copies elsewhere.
- Metadata-based recovery restores files with context; carving finds files by headers and footers in raw data.
- Validate recovered files, report method and offsets, and be clear that carved files lack names and timestamps.

## Key terms

- **Unallocated space:** Blocks not assigned to any current file.
- **File carving:** Recovering files from raw data by their structure.
- **Header / footer:** Byte patterns marking a file type's start and end.
- **Fragmentation:** A file stored in non-contiguous pieces.
- **Volume shadow copy:** A Windows snapshot of a volume at an earlier time.
