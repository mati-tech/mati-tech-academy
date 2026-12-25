---
title: Metadata and timestamps
module: 2
position: 3
minutes: 40
objectives:
  - Interpret MAC and birth times
  - Extract document and image metadata
  - Recognise timestamp manipulation
skills: [forensic-artefact-analysis]
sources:
  - title: "SANS: Windows forensic analysis poster (timestamp rules)"
    url: https://www.sans.org/posters/windows-forensic-analysis/
  - title: "CIPA DC-008: Exif 2.32 specification"
    url: https://www.cipa.jp/std/documents/download_e.html?DC-008-Translation-2019-E
  - title: "ECMA-376: Office Open XML (core properties)"
    url: https://ecma-international.org/publications-and-standards/standards/ecma-376/
---

## Why this matters

"When?" is often the decisive question: was the file copied before or after the employee resigned? Was the document created before the contract was signed? Answers come from **timestamps** in the file system and **metadata** embedded inside files (photos record the camera and time; Office documents record authors and edit times). Both are powerful and both can be wrong, misread or deliberately falsified, so examiners must know what each timestamp means and how to cross-check it.

## File system timestamps

| Timestamp | ext4 | NTFS | Meaning (typical) |
|---|---|---|---|
| **M**odified | mtime | Modified | Content last changed |
| **A**ccessed | atime | Accessed | Content last read (often disabled or updated lazily: `relatime`, NTFS default off since Vista) |
| **C**hanged | ctime | MFT entry modified | Metadata last changed (permissions, rename, content) |
| **B**irth | crtime | Created | File created on this volume |

Behaviour depends on the operation and OS: on Windows, **copying** a file usually gives the copy a new creation time but keeps the original's modified time, so a file whose modified time is **earlier** than its creation time is a classic sign it was copied there. Moving within a volume keeps the times. Always interpret with the OS's documented rules (the SANS poster summarises Windows behaviour) and test when it matters.

## Metadata inside files and manipulation

The example creates a photo with EXIF metadata and a Word document with core properties, extracts both, then shows **timestomping**: changing a file's modified time to look older, and how the ctime (which the user can't set) exposes it:

```python
import os, io, time, zipfile, tempfile, datetime as dt
from PIL import Image
d = tempfile.mkdtemp()

img = Image.new("RGB", (64, 48), (200, 180, 40)); exif = Image.Exif()
exif[0x010F], exif[0x0110], exif[0x0132] = "Canon", "Canon EOS R6", "2026:11:02 18:41:07"   # Make, Model, DateTime
exif[0x8769] = {0x9003: "2026:11:02 18:41:07"}                                              # DateTimeOriginal (Exif IFD)
img.save(f"{d}/IMG_4471.jpg", exif=exif)
e = Image.open(f"{d}/IMG_4471.jpg").getexif()
print("EXIF:", {"Make": e.get(0x010F), "Model": e.get(0x0110), "DateTimeOriginal": e.get_ifd(0x8769).get(0x9003)})

core = """<?xml version="1.0" encoding="UTF-8"?><cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties"
 xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
 <dc:creator>j.smith</dc:creator><cp:lastModifiedBy>m.karimi</cp:lastModifiedBy><cp:revision>14</cp:revision>
 <dcterms:created xsi:type="dcterms:W3CDTF">2026-09-14T08:12:00Z</dcterms:created>
 <dcterms:modified xsi:type="dcterms:W3CDTF">2026-11-28T21:55:00Z</dcterms:modified></cp:coreProperties>"""
with zipfile.ZipFile(f"{d}/pricing_strategy.docx", "w") as z: z.writestr("docProps/core.xml", core)
import xml.etree.ElementTree as ET
root = ET.fromstring(zipfile.ZipFile(f"{d}/pricing_strategy.docx").read("docProps/core.xml"))
print("DOCX core properties:", {el.tag.split('}')[1]: el.text for el in root})

path = f"{d}/exported_contacts.csv"; open(path, "w").write("name,email\n")
time.sleep(1.1)
old = dt.datetime(2025, 3, 1, 9, 0).timestamp()
os.utime(path, (old, old))                                      # timestomp: pretend the file is from March 2025
st = os.stat(path); fmt = lambda t: dt.datetime.fromtimestamp(t).strftime("%Y-%m-%d %H:%M:%S")
print(f"mtime {fmt(st.st_mtime)}  atime {fmt(st.st_atime)}  ctime {fmt(st.st_ctime)}")
print("suspicious: ctime is much later than mtime ->", st.st_ctime - st.st_mtime > 86400)
```

```text
EXIF: {'Make': 'Canon', 'Model': 'Canon EOS R6', 'DateTimeOriginal': '2026:11:02 18:41:07'}
DOCX core properties: {'creator': 'j.smith', 'lastModifiedBy': 'm.karimi', 'revision': '14', 'created': '2026-09-14T08:12:00Z', 'modified': '2026-11-28T21:55:00Z'}
mtime 2025-03-01 09:00:00  atime 2025-03-01 09:00:00  ctime 2026-12-25 12:01:29
suspicious: ctime is much later than mtime -> True
```

The document says it was created by `j.smith` but last saved by `m.karimi` after 14 revisions; the photo records a camera and the moment it was taken. The timestomped file claims March 2025, but its ctime (set by the kernel when `utime` changed the metadata) is today. On NTFS the equivalent check compares `$STANDARD_INFORMATION` times (easy to change) with `$FILE_NAME` times (harder), and looks for zeroed sub-second values typical of some timestomping tools.

## Cross-checking times

- **Time zones**: NTFS and most logs store UTC; FAT and EXIF store local time without a zone. Note the system's time zone setting (Windows registry, `/etc/localtime`).
- **Clock accuracy**: compare the device clock with a reference at seizure; record any offset.
- **Corroborate** with independent sources: logs, journals ($UsnJrnl, ext4 journal), email timestamps, cloud audit logs, backups.
- **Metadata can be edited** with ordinary tools (exiftool, Office's "remove personal information"), so treat it as a claim to be tested.

## Common mistakes

- **Treating "accessed" as proof someone read a file.**
- **Mixing time zones** in a report.
- **Assuming created time is when the content was first made** (copies get new creation times).
- **Trusting embedded metadata** without corroboration.
- **Ignoring clock offsets** of the device.

## Try it

On a USB stick (FAT32) you find `designs.zip` with modified time 2026-10-03 14:22 and created time 2026-11-29 17:05. The employee resigned on 2026-11-30. What does this suggest, and what do you check next?

Possible answer: modified earlier than created suggests the file was **copied** onto the stick on 2026-11-29 at 17:05 (local time, since FAT has no time zone), while its content dates from 3 October. Next: confirm the stick's time zone and the source computer's clock; look on the employee's laptop for the original file and evidence of copying (USB device history in the registry, jump lists/LNK files showing `designs.zip` opened from the removable drive, $UsnJrnl entries, and event logs for the USB connection) to tie the copy to that device and user.

## Summary

- File system timestamps (modified, accessed, changed, birth) depend on the OS and operation; copies often show modified before created.
- Embedded metadata (EXIF, Office core properties) reveals devices, authors and edit history, but can be edited.
- Detect manipulation by comparing independent times (ctime, NTFS's $FILE_NAME, journals, logs), and handle time zones and clock offsets carefully.

## Key terms

- **MAC(B) times:** Modified, accessed, changed and birth timestamps.
- **EXIF:** Metadata embedded in photos by cameras and phones.
- **Core properties:** Office document metadata such as author and revision.
- **Timestomping:** Deliberately altering file timestamps.
- **$STANDARD_INFORMATION / $FILE_NAME:** NTFS attributes holding two sets of timestamps.
