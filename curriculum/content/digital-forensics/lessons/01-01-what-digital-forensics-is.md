---
title: What digital forensics is
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Describe the forensic process
  - Distinguish forensics from incident response
  - Explain legal and ethical limits
skills: [forensic-evidence-handling]
sources:
  - title: "NIST SP 800-86: Guide to integrating forensic techniques into incident response"
    url: https://csrc.nist.gov/pubs/sp/800/86/final
  - title: "ISO/IEC 27037: Guidelines for identification, collection, acquisition and preservation of digital evidence"
    url: https://www.iso.org/standard/44381.html
  - title: "UK Association of Chief Police Officers: Good practice guide for digital evidence"
    url: https://www.digital-detective.net/digital-forensics-documents/ACPO_Good_Practice_Guide_for_Digital_Evidence_v5.pdf
---

## Why this matters

Almost every investigation today involves digital evidence: a ransomware attack, an employee leaving with customer lists, fraud, harassment, or a crime where a phone holds the key messages. **Digital forensics** is the discipline of finding, preserving, analysing and presenting that evidence so that the conclusions are **reliable and defensible**, whether in a courtroom, a disciplinary hearing, a regulator's inquiry or an internal incident review. Done carelessly, evidence gets altered, conclusions can't be supported, and guilty parties go free or innocent people are blamed.

## The forensic process

NIST SP 800-86 describes four phases:

1. **Collection**: identify sources of evidence (computers, phones, servers, cloud accounts, logs) and acquire them while preserving integrity.
2. **Examination**: process the data (parse file systems, decode artefacts, filter and search) to extract what's relevant.
3. **Analysis**: interpret the results to answer the investigation's questions: what happened, when, how, and who was involved.
4. **Reporting**: present findings clearly, with methods and limitations, so others can review and repeat them.

Core principles (from ACPO and ISO/IEC 27037): don't change original evidence; when you must (live systems), be competent and explain what you did; keep an audit trail so an independent examiner could reach the same result; and the person in charge is responsible for following these rules.

## Forensics and incident response

| | Incident response | Digital forensics |
|---|---|---|
| Main goal | Contain and recover quickly | Establish facts reliably |
| Speed versus rigour | Speed first | Rigour first |
| Output | Restored service, lessons learned | Evidence and a defensible report |
| Overlap | Triage, log analysis, memory capture | Same techniques, stricter documentation |

In practice they combine as **DFIR**: responders collect evidence in a forensically sound way from the start, so that if an incident becomes a legal matter, the evidence still holds.

## A first look: files aren't what their names say

Investigators never trust file names or extensions. Files have **signatures** (magic bytes) at the start that reveal their real type. This example creates a small evidence folder where one "text file" is really something else:

```python
import os, tempfile, zipfile, io
SIGNATURES = {b"\x89PNG\r\n\x1a\n": "PNG image", b"\xff\xd8\xff": "JPEG image", b"%PDF-": "PDF document",
              b"PK\x03\x04": "ZIP archive (also DOCX/XLSX/APK)", b"\x7fELF": "Linux executable (ELF)", b"MZ": "Windows executable (PE)"}
def real_type(path):
    head = open(path, "rb").read(16)
    for sig, name in SIGNATURES.items():
        if head.startswith(sig): return name
    return "text" if all(32 <= b < 127 or b in (9, 10, 13) for b in head) else "unknown binary"

d = tempfile.mkdtemp()
open(f"{d}/notes.txt", "w").write("Meeting at 10:00 about Q3 budget\n")
buf = io.BytesIO()
with zipfile.ZipFile(buf, "w") as z: z.writestr("customers.csv", "id,name,email\n1,Ana,ana@example.com\n")
open(f"{d}/holiday_photos.txt", "wb").write(buf.getvalue())       # a ZIP renamed to look harmless
open(f"{d}/report.pdf", "wb").write(b"%PDF-1.7\n% sample\n")
for name in sorted(os.listdir(d)):
    ext_says, really = os.path.splitext(name)[1], real_type(f"{d}/{name}")
    flag = "  <-- extension mismatch" if (ext_says == ".txt") != (really == "text") else ""
    print(f"{name:20} extension {ext_says:5} signature: {really}{flag}")
```

```text
holiday_photos.txt   extension .txt  signature: ZIP archive (also DOCX/XLSX/APK)  <-- extension mismatch
notes.txt            extension .txt  signature: text
report.pdf           extension .pdf  signature: PDF document
```

Forensic tools do this at scale (Autopsy's "extension mismatch" module, `file`, libmagic) because hiding data under innocent names is one of the oldest tricks.

## Legal and ethical limits

- **Authority**: you need legal authority to examine a device: a warrant, the owner's consent, an employer's policy covering company devices, or a contract. Without it, the evidence may be inadmissible and you may break the law.
- **Scope**: examine only what the authority covers; privileged (lawyer-client) or personal data may need special handling.
- **Privacy laws** (GDPR and others) apply to the personal data you process.
- **Impartiality**: look for evidence that **exonerates** as well as incriminates; report what the evidence shows, not what the client hopes.
- **Competence**: use validated tools and methods you can explain, and stay within your expertise.

## Common mistakes

- **Examining the original device** instead of a verified copy.
- **Trusting file names, extensions or timestamps** without corroboration.
- **No written notes** of what was done and when.
- **Acting without clear authority** or beyond its scope.
- **Confirmation bias**: looking only for evidence that fits a theory.

## Try it

A manager asks you to "look through" a former employee's laptop to prove they took customer data. What do you establish before touching it?

Possible answer: the authority (company ownership of the laptop and an acceptable-use policy permitting examination, ideally confirmed by HR and legal), the scope (which questions: data copied to USB or cloud in the last month?), whether the matter may go to court (so full forensic rigour and possibly an external examiner), chain of custody from the moment it was collected, and a plan to image the disk and work only on the verified copy. Also: stay neutral; the evidence may show nothing was taken.

## Summary

- Digital forensics finds, preserves, analyses and reports digital evidence so conclusions are reliable and defensible.
- The process runs collection, examination, analysis and reporting; never change originals, keep an audit trail.
- Forensics shares techniques with incident response but prioritises rigour; legal authority, scope, privacy and impartiality set its limits.

## Key terms

- **Digital forensics:** The scientific examination of digital evidence.
- **DFIR:** Digital forensics and incident response combined.
- **File signature (magic bytes):** Bytes at the start of a file that identify its type.
- **Audit trail:** A record of every action taken on evidence.
- **Admissibility:** Whether evidence may be used in legal proceedings.
