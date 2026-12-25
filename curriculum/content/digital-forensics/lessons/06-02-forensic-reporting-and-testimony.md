---
title: Forensic reporting and testimony
module: 6
position: 2
minutes: 40
objectives:
  - Write a clear forensic report
  - Separate facts from interpretation
  - Prepare to explain findings
skills: [forensic-timeline-reporting]
sources:
  - title: "UK Forensic Science Regulator: Codes of practice and conduct"
    url: https://www.gov.uk/government/publications/statutory-code-of-practice-for-forensic-science-activities
  - title: "US Federal Rules of Evidence, Rule 702: Testimony by expert witnesses"
    url: https://www.law.cornell.edu/rules/fre/rule_702
  - title: "SWGDE: Best practices for digital forensic reporting"
    url: https://www.swgde.org/documents/published-complete-listing/
---

## Why this matters

The report is the product of a forensic investigation: it's what lawyers, judges, HR panels, regulators and managers actually read. Excellent technical work is wasted if the report is unclear, overstates findings, or can't be reproduced. In legal settings, the examiner may have to defend every sentence under cross-examination, and rules such as the US Federal Rules of Evidence (Rule 702) require that expert opinion rests on sufficient facts and reliable methods, reliably applied.

## Structure of a forensic report

1. **Summary**: the questions asked and short answers, in plain language.
2. **Scope and authority**: who requested the work, under what authority, what was in and out of scope.
3. **Evidence**: each item with identifiers, acquisition details, hashes and chain of custody references.
4. **Methods and tools**: what was done, with tool names and versions, so another examiner could repeat it.
5. **Findings**: facts, each with its source (artefact, path, offset, record), then interpretations clearly marked.
6. **Limitations**: what couldn't be examined or determined, and alternative explanations considered.
7. **Conclusions**: answers to the questions, with the strength of support.
8. **Appendices**: timelines, tables, screenshots, hash lists, glossary.

## Facts, interpretations and opinions

| Type | Example |
|---|---|
| **Fact** (observation) | "The SYSTEM hive records a USB device with serial 4C530001, first connected 2026-11-29 16:40 UTC." |
| **Interpretation** | "This indicates the device was connected to the laptop at that time." |
| **Opinion** (expert evaluation) | "In my opinion the findings provide strong support for the proposition that files were copied to this device during the session of user ana, rather than by an automated process." |

Use cautious, precise language ("consistent with", "indicates", "provides support for"), quantify where possible, and avoid words like "proves" unless the evidence truly allows. Report findings that weaken the case as well as those that support it.

## Producing exhibit tables

Reports need accurate, repeatable tables. Generating them from the case data (rather than typing them) avoids transcription errors, and re-verifying hashes at report time confirms that the evidence analysed is still the evidence acquired:

```python
import hashlib, os, tempfile, datetime as dt
d = tempfile.mkdtemp()
# small stand-in files for the real evidence items
items = {"EV-01": ("Laptop SSD image (Samsung PM9A1, S/N S6EM...)", b"disk image bytes" * 50000),
         "EV-02": ("M365 mailbox export for ana@company.example", b"mailbox export" * 20000),
         "EV-03": ("Proxy log export 2026-11-15 to 2026-12-01", b"proxy log lines" * 30000)}
acquisition = {}
for ev, (desc, data) in items.items():
    path = os.path.join(d, ev + ".bin"); open(path, "wb").write(data)
    acquisition[ev] = hashlib.sha256(data).hexdigest()                    # recorded in the custody log at acquisition

print("| Item | Description | Size | SHA-256 (first 16) | Verified at reporting |")
print("| --- | --- | --- | --- | --- |")
for ev, (desc, _) in items.items():
    path = os.path.join(d, ev + ".bin")
    now = hashlib.sha256(open(path, "rb").read()).hexdigest()
    print(f"| {ev} | {desc} | {os.path.getsize(path) / 1e6:.2f} MB | {now[:16]} | {'yes' if now == acquisition[ev] else 'NO: MISMATCH'} |")

findings = [("F1", "fact", "USBSTOR: device S/N 4C530001 first connected 2026-11-29 16:40 UTC", "EV-01: SYSTEM hive, ControlSet001\\Enum\\USBSTOR"),
            ("F2", "fact", "Proxy: POST of 1.9 GB to drive.example-share.com at 16:57 UTC, user ana", "EV-03: line 482,117"),
            ("F3", "interpretation", "F1 and LNK/shellbag records indicate files were copied to the USB device in ana's session", "F1, EV-01 jump lists"),
            ("F4", "limitation", "The content of the 1.9 GB upload cannot be determined from available evidence", "EV-03")]
print()
for fid, kind, text, ref in findings: print(f"{fid} [{kind:14}] {text}  (source: {ref})")
print(f"\nreport generated {dt.datetime(2026, 12, 6, 15, 0):%Y-%m-%d %H:%M} UTC; all evidence hashes re-verified")
```

```text
| Item | Description | Size | SHA-256 (first 16) | Verified at reporting |
| --- | --- | --- | --- | --- |
| EV-01 | Laptop SSD image (Samsung PM9A1, S/N S6EM...) | 0.80 MB | 2912f95a16db98b1 | yes |
| EV-02 | M365 mailbox export for ana@company.example | 0.28 MB | c2c44597c1bd9844 | yes |
| EV-03 | Proxy log export 2026-11-15 to 2026-12-01 | 0.45 MB | d9c0adb0601d4488 | yes |

F1 [fact          ] USBSTOR: device S/N 4C530001 first connected 2026-11-29 16:40 UTC  (source: EV-01: SYSTEM hive, ControlSet001\Enum\USBSTOR)
F2 [fact          ] Proxy: POST of 1.9 GB to drive.example-share.com at 16:57 UTC, user ana  (source: EV-03: line 482,117)
F3 [interpretation] F1 and LNK/shellbag records indicate files were copied to the USB device in ana's session  (source: F1, EV-01 jump lists)
F4 [limitation    ] The content of the 1.9 GB upload cannot be determined from available evidence  (source: EV-03)

report generated 2026-12-06 15:00 UTC; all evidence hashes re-verified
```

Each finding is numbered, labelled as fact, interpretation or limitation, and points to its source, so a reviewer (or opposing expert) can check it.

## Testimony

- **Know your report** and your notes thoroughly; your notes can be disclosed.
- **Explain simply**: analogies (a file system's index like a library catalogue) help non-technical audiences, without distorting.
- **Stay within your expertise and your evidence**; it's fine to say "I don't know" or "that's outside what I examined".
- **Remain impartial**: your duty is to the court or decision-maker, not the side that hired you.
- **Expect challenges** to tools (validated? versions?), methods (repeatable?), chain of custody, and alternative explanations. Peer review before submission catches weaknesses first.

## Common mistakes

- **Jargon-heavy reports** that decision-makers can't follow.
- **Mixing facts and opinions** without labels.
- **Missing tool versions, hashes or sources.**
- **Overstated conclusions** ("proves", "certainly").
- **Omitting limitations** or contrary findings.

## Try it

Rewrite this sentence for a report: "The suspect stole the files using a USB and then deleted the evidence with CCleaner to hide it."

Possible answer: "A USB storage device (serial 4C530001) was connected to the laptop on 29 November 2026 at 16:40 UTC, and records associated with user account 'ana' indicate that the file designs.zip was present on that device and opened from it at 16:53 UTC (findings F1–F3). CCleaner was executed on 30 November 2026 at 18:02 UTC (prefetch, finding F7), after which the Chrome history database contained no entries. Who operated the account, and the purpose of these actions, are matters for the decision-maker; the evidence is consistent with the files being copied to the device and browser history being cleared."

## Summary

- A forensic report covers summary, scope, evidence, methods, findings, limitations and conclusions, enabling review and repetition.
- Label facts, interpretations and opinions; use precise, cautious language and include contrary evidence.
- Generate exhibit tables from data, re-verify hashes, and prepare to explain findings impartially and simply.

## Key terms

- **Expert witness:** A person permitted to give opinion evidence based on expertise.
- **Finding:** A numbered, sourced observation in a report.
- **Limitation:** Something the examination couldn't determine.
- **Peer review:** Independent review of work before it's issued.
- **Cross-examination:** Questioning by the opposing side in proceedings.
