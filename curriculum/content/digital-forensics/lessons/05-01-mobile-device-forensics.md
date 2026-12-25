---
title: Mobile device forensics
module: 5
position: 1
minutes: 40
objectives:
  - Describe mobile extraction types
  - Find evidence in app databases
  - Handle encryption and locked devices
skills: [forensic-artefact-analysis]
sources:
  - title: "NIST SP 800-101 Rev. 1: Guidelines on mobile device forensics"
    url: https://csrc.nist.gov/pubs/sp/800/101/r1/final
  - title: "Android Open Source Project: Telephony provider (SMS and calls)"
    url: https://developer.android.com/reference/android/provider/Telephony.Sms
  - title: "Apple Platform Security guide: Data protection"
    url: https://support.apple.com/guide/security/data-protection-overview-secf6276da8a/web
---

## Why this matters

Phones hold more about a person's life than any other device: messages, calls, contacts, photos with locations, app activity, health data and movement history. In many investigations (fraud, harassment, insider threats, serious crime) the decisive evidence is on a phone. But phones are also the hardest devices to examine: strong encryption, locked screens, constant network activity, frequent OS updates and hundreds of apps each storing data differently.

## Handling and extraction

**Seizure:** keep the device powered in its current state if possible (a phone that has been unlocked since boot, "after first unlock", has more data accessible than one that's been restarted), isolate it from networks (Faraday bag, airplane mode) to prevent remote wipe, and record its state, screen and any visible notifications with photos.

| Extraction type | What you get | Notes |
|---|---|---|
| **Manual** | Photos of the screen | Last resort; quick triage |
| **Logical** | Data the OS exposes: backups (iTunes/Finder, ADB backup), contacts, messages | Needs an unlocked or trusted device |
| **File system (full file system)** | App sandboxes and databases, system logs, more deleted data | Usually needs an exploit or agent; tools such as Cellebrite, Magnet GrayKey/AXIOM, MSAB XRY, open-source iLEAPP/ALEAPP for parsing |
| **Physical / chip-off** | Raw storage | Largely ineffective on modern encrypted phones |
| **Cloud** | iCloud, Google account backups and synced data | With credentials or legal process (lesson 5.2) |

Modern iPhones and Android devices encrypt storage with keys tied to hardware and the passcode; without the passcode (or a lawful vendor tool exploiting a vulnerability), much data is inaccessible. Legal authority for unlocking and for accessing cloud data must be clear.

## App databases

Most app data lives in **SQLite** databases plus `plist` (iOS) or XML/protobuf files. Each app has its own schema and time format. The example builds Android-style SMS and call log tables and an iOS-style message table, then normalises their different timestamps:

```python
import sqlite3, datetime as dt
UTC = dt.timezone.utc
unix_ms = lambda ms: dt.datetime.fromtimestamp(ms / 1000, UTC)                         # Android: ms since 1970
apple_ns = lambda ns: dt.datetime(2001, 1, 1, tzinfo=UTC) + dt.timedelta(microseconds=ns // 1000)   # iOS: ns since 2001
db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE sms (_id INTEGER PRIMARY KEY, address TEXT, date INTEGER, type INTEGER, body TEXT);   -- type 1 inbox, 2 sent
CREATE TABLE calls (_id INTEGER PRIMARY KEY, number TEXT, date INTEGER, duration INTEGER, type INTEGER); -- 1 in, 2 out, 3 missed
CREATE TABLE message (ROWID INTEGER PRIMARY KEY, handle TEXT, date INTEGER, is_from_me INTEGER, text TEXT);  -- iOS sms.db style
""")
db.executemany("INSERT INTO sms VALUES (NULL,?,?,?,?)", [
    ("+905551112233", 1796035200000, 2, "Have the files. Meet tomorrow?"),
    ("+905551112233", 1796035500000, 1, "Yes 10am, bring the USB"),
])
db.executemany("INSERT INTO calls VALUES (NULL,?,?,?,?)", [("+905551112233", 1796071800000, 312, 2)])
db.executemany("INSERT INTO message VALUES (NULL,?,?,?,?)", [("+905551112233", 818067600000000000, 0, "Got it. Payment sent.")])

timeline = []
for addr, d, t, body in db.execute("SELECT address, date, type, body FROM sms"):
    timeline.append((unix_ms(d), "Android SMS", ("sent to " if t == 2 else "received from ") + addr, body))
for num, d, dur, t in db.execute("SELECT number, date, duration, type FROM calls"):
    timeline.append((unix_ms(d), "Android call", {1: "incoming", 2: "outgoing", 3: "missed"}[t] + " " + num, f"{dur // 60} min {dur % 60} s"))
for h, d, me, text in db.execute("SELECT handle, date, is_from_me, text FROM message"):
    timeline.append((apple_ns(d), "iPhone iMessage/SMS", ("sent to " if me else "received from ") + h, text))
for t, src, who, what in sorted(timeline):
    print(f"{t:%Y-%m-%d %H:%M} UTC  {src:20} {who:30} {what}")
```

```text
2026-11-30 10:40 UTC  Android SMS          sent to +905551112233          Have the files. Meet tomorrow?
2026-11-30 10:45 UTC  Android SMS          received from +905551112233    Yes 10am, bring the USB
2026-11-30 20:50 UTC  Android call         outgoing +905551112233         5 min 12 s
2026-12-04 09:00 UTC  iPhone iMessage/SMS  received from +905551112233    Got it. Payment sent.
```

Two phones with different formats (Unix milliseconds on Android, nanoseconds since 2001 on iOS) line up into one conversation once normalised. In real extractions, also check: deleted records (SQLite free pages and the `-wal` write-ahead log often keep deleted messages), attachments folders, notification databases, location data (photos' EXIF, Google Location History, iOS `Cache.sqlite`/`routined`), and third-party messaging apps (WhatsApp `msgstore.db`, Signal and Telegram, often encrypted at rest).

## Common mistakes

- **Letting the phone connect to networks** after seizure.
- **Restarting the device**, moving it to a less accessible state.
- **Ignoring SQLite WAL and free pages** where deleted messages survive.
- **Wrong time epochs** for each app.
- **Over-relying on a single tool's parsing** without validation on known data.

## Try it

A phone extraction shows an SMS thread with a gap: messages on 1 and 3 December, nothing on 2 December, although the call log shows three calls to the same number on 2 December. What might explain this and how do you check?

Possible answer: messages from 2 December may have been deleted, sent through another app (WhatsApp, Signal), or never existed. Check the SMS database's WAL file and free pages for deleted records, the SMS `_id` sequence for gaps (deleted rows leave missing IDs), other messaging apps' databases, notification history, cloud backups taken before 2 December, and the other party's phone or carrier records (via legal process) for message metadata.

## Summary

- Phones need careful seizure (powered state, network isolation) and the strongest feasible extraction: logical, full file system or cloud.
- Evidence lives mainly in app SQLite databases and plists, each with its own schema and time epoch.
- Normalise times, look for deleted records in WAL and free pages, and validate tool output.

## Key terms

- **Logical extraction:** Collecting data the device OS exposes.
- **Full file system extraction:** Copying app sandboxes and system files.
- **After first unlock (AFU):** A phone state where more data is decrypted.
- **SQLite WAL:** A write-ahead log file that may hold recent and deleted records.
- **Apple absolute time:** Seconds (or nanoseconds) since 2001-01-01 UTC.
