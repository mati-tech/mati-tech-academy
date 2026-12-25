---
title: Anti-forensics and evidence integrity
module: 5
position: 3
minutes: 40
objectives:
  - Recognise wiping, encryption and hiding
  - Detect timestamp and log tampering
  - Report the limits of evidence
skills: [forensic-artefact-analysis]
sources:
  - title: "MITRE ATT&CK: Indicator removal (T1070)"
    url: https://attack.mitre.org/techniques/T1070/
  - title: "Simson Garfinkel: Anti-forensics: techniques, detection and countermeasures"
    url: https://simson.net/ref/2007/slides-ICIW.pdf
  - title: "NIST SP 800-88 Rev. 1: Guidelines for media sanitization"
    url: https://csrc.nist.gov/pubs/sp/800/88/r1/final
---

## Why this matters

Skilled adversaries and careful insiders try to destroy, hide or falsify evidence: wiping files, clearing logs, changing timestamps, encrypting data, hiding it in unusual places. Anti-forensics rarely leaves **nothing**: the act of wiping or tampering usually leaves its own traces, and those traces can be strong evidence of intent. Examiners must recognise these techniques, detect them, and report honestly what the remaining evidence can and can't show.

## Common techniques and their traces

| Technique | Examples | Traces it often leaves |
|---|---|---|
| **Wiping** | SDelete, `shred`, CCleaner, `cipher /w` | Zeroed or random-filled regions, the wiping tool's prefetch/UserAssist entries, `$UsnJrnl` records of renamed files (SDelete renames before deleting) |
| **Log clearing** | `wevtutil cl`, `history -c`, editing `auth.log` | Event 1102/104, gaps in record IDs, logs forwarded elsewhere, inconsistent timestamps |
| **Timestomping** | `SetFileTime`, `touch -d` | $SI vs $FN mismatch, ctime later than mtime, zeroed sub-seconds (lesson 2.3) |
| **Encryption** | VeraCrypt containers, encrypted archives, BitLocker | High-entropy files with no known header, encryption tool artefacts, keys in memory |
| **Hiding** | Alternate data streams, steganography, hidden partitions, renamed extensions, cloud storage | Signature mismatches (lesson 1.1), ADS listings, unusual partition layouts |
| **Destruction or reset** | Factory resets, physical damage | Reset timestamps, the act itself as evidence |

## Detecting wiping, encryption and log gaps

**Entropy** measures how random data looks (0 to 8 bits per byte). Plain text usually sits around 4–5 (this very repetitive sample is just under 4), compressed or encrypted data close to 8, and wiped regions are either 0 (zeros) or close to 8 (random overwrite). Scanning a disk by blocks highlights unusual regions. Log tampering can show up as gaps in **sequence numbers**: Windows event records carry an incrementing `EventRecordID`.

```python
import math, os, zlib
from collections import Counter
def entropy(block):
    counts = Counter(block); n = len(block)
    return abs(-sum(c / n * math.log2(c / n) for c in counts.values()))
text = ("Quarterly results: revenue grew in all regions except the north. " * 70).encode()
blocks = {
    "document text": text[:4096],
    "zip-compressed text": zlib.compress(os.urandom(2048) + text)[:4096],
    "wiped with zeros": bytes(4096),
    "wiped with random data / encrypted": os.urandom(4096),
}
for name, b in blocks.items():
    e = entropy(b); verdict = "wiped (zeros)" if e < 0.1 else "random-looking: encrypted, compressed or wiped" if e > 7.5 else "structured data"
    print(f"{name:36} entropy {e:4.2f} bits/byte -> {verdict}")

record_ids = list(range(48210, 48390)) + list(range(48612, 48700))      # EventRecordIDs exported from a Security log
gaps = [(a, b) for a, b in zip(record_ids, record_ids[1:]) if b != a + 1]
for a, b in gaps: print(f"\nEventRecordID gap: {a} -> {b} ({b - a - 1} records missing)")
```

```text
document text                        entropy 3.97 bits/byte -> structured data
zip-compressed text                  entropy 7.92 bits/byte -> random-looking: encrypted, compressed or wiped
wiped with zeros                     entropy 0.00 bits/byte -> wiped (zeros)
wiped with random data / encrypted   entropy 7.96 bits/byte -> random-looking: encrypted, compressed or wiped

EventRecordID gap: 48389 -> 48612 (222 records missing)
```

Entropy alone can't tell encrypted data from compressed data or random wiping: a ZIP file is high entropy too. The interpretation needs context: is there a known header (lesson 1.1)? Is the high-entropy file exactly a round size like 500 MB with no header (typical of a VeraCrypt container)? Did a wiping tool run (lesson 3.1)? The 222 missing event records show that part of the log was removed (selective deletion or tampering, since a normal clear resets the log and leaves event 1102); the missing period is itself a finding.

## Reporting the limits

When anti-forensics has been used, say so precisely:

- State what was **observed** ("records 48390–48611 are missing; event 1102 is absent"), not only conclusions.
- Explain **alternative explanations** (log size limits overwriting old events, corruption, crashes) and why you do or don't think they apply.
- Say what **can't** be determined ("the content of the wiped region cannot be recovered").
- Present the anti-forensic activity itself as evidence where relevant (who ran the wiping tool, when, and how that relates to the investigation, for example the day after being notified of the investigation).

## Common mistakes

- **Concluding "nothing happened"** from missing evidence.
- **Equating high entropy with encryption** without context.
- **Missing selective log edits** because no clearing event exists.
- **Ignoring artefacts of the anti-forensic tool itself.**
- **Overstating intent** when innocent explanations exist.

## Try it

On a laptop you find: CCleaner's prefetch file showing it ran on 30 November at 18:02, an empty browser history, and a 4 GB file `C:\Users\ana\Music\backup.dat` with no recognisable header and entropy 7.99. The employee was told of the investigation on 30 November at 17:30. What do you report?

Possible answer: report facts: CCleaner executed at 18:02 on 30 November (prefetch, with run count and paths it referenced), browser history is empty (consistent with clearing; check other browsers, sync, DNS cache, proxy logs), and a 4 GB high-entropy file without a header exists in Music, consistent with an encrypted container (check for VeraCrypt installation artefacts, mounted volume history in the registry, memory for keys). Note the timing (32 minutes after notification) as relevant context, and state alternative explanations (routine clean-up) and what can't be determined (the deleted history's contents; the container's contents without a key).

## Summary

- Anti-forensics includes wiping, log clearing, timestomping, encryption and hiding; each tends to leave traces.
- Entropy analysis, sequence gaps, timestamp comparisons and tool artefacts detect it, interpreted in context.
- Report observations, alternatives and limits precisely; anti-forensic activity can itself be significant evidence.

## Key terms

- **Anti-forensics:** Techniques to hinder forensic analysis.
- **Entropy:** A measure of randomness in data, 0 to 8 bits per byte.
- **Alternate data stream (ADS):** Hidden extra content attached to an NTFS file.
- **EventRecordID:** Sequential number of a Windows event log record.
- **Steganography:** Hiding data inside other data such as images.
