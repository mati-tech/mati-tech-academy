---
title: "Case study: investigating insider data theft"
module: 6
position: 1
minutes: 50
objectives:
  - Plan an investigation
  - Correlate evidence across sources
  - Reach supported conclusions
skills: [forensic-timeline-reporting]
sources:
  - title: "CERT Insider Threat Center: Common sense guide to mitigating insider threats"
    url: https://insights.sei.cmu.edu/library/common-sense-guide-to-mitigating-insider-threats-seventh-edition/
  - title: "NIST SP 800-86: Guide to integrating forensic techniques into incident response"
    url: https://csrc.nist.gov/pubs/sp/800/86/final
  - title: "SANS: Windows forensic analysis poster"
    url: https://www.sans.org/posters/windows-forensic-analysis/
---

## Why this matters

Insider data theft is one of the most common cases a corporate examiner handles: an employee leaving for a competitor takes designs, price lists or customer data. These cases often go to court or arbitration, the suspect is usually a legitimate user with real access (so "they accessed it" proves little), and the outcome affects someone's career. Success depends on planning, correlating independent artefacts, and conclusions that go no further than the evidence.

## The case

Ana, a senior engineer, resigned on 30 November 2026 to join a competitor. A colleague reported that she seemed to be "copying a lot" in her last week. Legal and HR authorised examination of her company laptop, her company Microsoft 365 account and the company's proxy logs, under the acceptable-use policy. Questions: (1) was company data copied off the laptop in the last two weeks, (2) what, (3) how and when, (4) by whom.

**Plan:** image the laptop (verified SHA-256); export mailbox and audit logs; export proxy and DHCP logs; record custody. Then examine USB history, file access artefacts, program execution, browser history, email and cloud audit logs, and build a timeline.

## Correlating the evidence

The findings from earlier lessons (these artefact types appear in lessons 2.3, 3.1, 4.3 and 5.3) are collected as individual observations, each tied to its source. The script groups them by **claim**, and rates a claim **strong** only when independent sources support it:

```python
from collections import defaultdict
obs = [  # (UTC time, source, observation, claim it supports)
 ("2026-11-28 20:41", "Chrome History", "search: 'how to send large files without it noticing'", "intent"),
 ("2026-11-29 13:45", "Chrome History", "downloaded WinSCP.exe", "transfer tool obtained"),
 ("2026-11-29 16:40", "USBSTOR / setupapi.dev.log", "SanDisk USB serial 4C530001 first connected", "USB copy"),
 ("2026-11-29 16:44", "Shellbags (ana)", "browsed E:\\ (volume label SANDISK)", "USB copy"),
 ("2026-11-29 16:51", "USB stick (FAT32)", "E:\\designs.zip created 19:51 local (UTC+3), modified 03 Oct", "USB copy"),
 ("2026-11-29 16:53", "LNK + jump list (ana)", "E:\\designs.zip opened, volume serial 4C53-0001", "USB copy"),
 ("2026-11-29 16:48", "UserAssist (ana)", "WinSCP.exe run from Downloads", "upload to external server"),
 ("2026-11-29 16:55", "Chrome History", "visited drive.example-share.com/upload", "upload to external server"),
 ("2026-11-29 16:57", "Proxy log (user ana, 10.0.4.31)", "POST drive.example-share.com 1.9 GB", "upload to external server"),
 ("2026-11-29 17:20", "M365 audit log", "email to personal address with attachment 'price_list_2027.xlsx'", "email to personal account"),
 ("2026-11-30 18:02", "Prefetch", "CCleaner run (count 1)", "anti-forensics"),
 ("2026-11-30 18:02", "Chrome History", "history empty after 18:02 (earlier entries recovered from WAL)", "anti-forensics"),
]
claims = defaultdict(list)
for t, src, what, claim in sorted(obs): claims[claim].append((t, src, what))
for claim, items in claims.items():
    sources = {s.split(" (")[0] for _, s, _ in items}
    rating = "strong" if len(sources) >= 3 else "moderate" if len(sources) == 2 else "single source"
    print(f"{claim:28} {rating:14} ({len(items)} observations, {len(sources)} independent sources)")
    for t, s, w in items: print(f"    {t}  {s:32} {w}")
```

```text
intent                       single source  (1 observations, 1 independent sources)
    2026-11-28 20:41  Chrome History                   search: 'how to send large files without it noticing'
transfer tool obtained       single source  (1 observations, 1 independent sources)
    2026-11-29 13:45  Chrome History                   downloaded WinSCP.exe
USB copy                     strong         (4 observations, 4 independent sources)
    2026-11-29 16:40  USBSTOR / setupapi.dev.log       SanDisk USB serial 4C530001 first connected
    2026-11-29 16:44  Shellbags (ana)                  browsed E:\ (volume label SANDISK)
    2026-11-29 16:51  USB stick (FAT32)                E:\designs.zip created 19:51 local (UTC+3), modified 03 Oct
    2026-11-29 16:53  LNK + jump list (ana)            E:\designs.zip opened, volume serial 4C53-0001
upload to external server    strong         (3 observations, 3 independent sources)
    2026-11-29 16:48  UserAssist (ana)                 WinSCP.exe run from Downloads
    2026-11-29 16:55  Chrome History                   visited drive.example-share.com/upload
    2026-11-29 16:57  Proxy log (user ana, 10.0.4.31)  POST drive.example-share.com 1.9 GB
email to personal account    single source  (1 observations, 1 independent sources)
    2026-11-29 17:20  M365 audit log                   email to personal address with attachment 'price_list_2027.xlsx'
anti-forensics               moderate       (2 observations, 2 independent sources)
    2026-11-30 18:02  Chrome History                   history empty after 18:02 (earlier entries recovered from WAL)
    2026-11-30 18:02  Prefetch                         CCleaner run (count 1)
```

Independent sources agree that a specific USB device was connected and that `designs.zip` was opened from and copied to it; that WinSCP was obtained and run; and that 1.9 GB was posted to an external file-sharing site through the proxy under Ana's account. The "intent" claim rests on one search and should be described cautiously, if at all. Note also what's **not** shown: the contents of the 1.9 GB upload (the proxy log shows size and destination, not files), and whether the USB stick (if recovered) still holds the data.

## Reaching conclusions

- **Attribution**: the activity happened under Ana's account on her assigned laptop, during working hours when badge records show her in the office, with no other interactive logons (Security log). That supports, but doesn't prove beyond doubt, that she performed it; say so in those terms.
- **Alternative explanations**: was copying to USB part of her job? (Check policy and her manager's statement.) Could malware have uploaded data? (No unknown processes in prefetch, Amcache or memory around that time; WinSCP UserAssist entries are under her profile.)
- **Scope**: report exactly which files are evidenced (designs.zip by name and size; price_list_2027.xlsx by email attachment) and what remains unknown.
- **Next steps** for legal: request preservation from the file-sharing provider, recovery of the USB device, and a review of the competitor's systems if a court orders it.

## Common mistakes

- **Starting without authority** or a clear scope.
- **Treating access as theft** (legitimate users access data every day).
- **Single-source conclusions.**
- **Ignoring exculpatory evidence** or alternative explanations.
- **Stating intent** that the evidence can't show.

## Try it

Defence counsel argues that the USB copy was a backup her manager asked for. Which evidence would support or weaken this argument?

Possible answer: support: an email or ticket from the manager requesting a backup, a history of similar backups (earlier USB connections in setupapi logs and shellbags), company policy permitting it, the stick being company-issued. Weaken: the device being personal and first connected that day, no request in email or chat, copying combined with uploads to a personal file-sharing account and email to a personal address, the timing just before resignation, and the CCleaner run after notification. The examiner reports these facts neutrally; weighing them is for the decision-makers.

## Summary

- Insider cases need clear authority, scope and questions, followed by careful collection from laptop, accounts and network logs.
- Correlate independent artefacts (USB history, shellbags, LNK, execution, browser, proxy, email, audit logs) to support each claim.
- Conclusions should state attribution carefully, consider alternatives and be explicit about what isn't known.

## Key terms

- **Insider threat:** Risk from people with legitimate access misusing it.
- **Corroboration:** Support for a finding from independent sources.
- **Attribution:** Linking activity to a specific person.
- **Exculpatory evidence:** Evidence suggesting innocence.
- **Preservation request:** A request asking a provider to keep data pending legal process.
