---
title: Email and browser artefacts
module: 4
position: 3
minutes: 40
objectives:
  - Trace emails through headers
  - Analyse browser history and downloads
  - Spot phishing evidence
skills: [forensic-artefact-analysis]
sources:
  - title: "RFC 5322: Internet message format"
    url: https://www.rfc-editor.org/rfc/rfc5322
  - title: "RFC 8601: Authentication-Results header (SPF, DKIM, DMARC)"
    url: https://www.rfc-editor.org/rfc/rfc8601
  - title: "Chromium source: history database schema"
    url: https://source.chromium.org/chromium/chromium/src/+/main:components/history/core/browser/history_database.cc
---

## Why this matters

Email and the web browser are where most attacks start (phishing) and where most user activity happens (searching, uploading, downloading, webmail and cloud storage). Email headers show the real path a message took, regardless of what the "From" line claims. Browser databases record what a user searched for, visited and downloaded, with precise times. Together they often answer "how did it start?" and "what did the user do?".

## Reading email headers

Each mail server a message passes through adds a `Received:` header **at the top**, so you read them **bottom-up** to follow the route. Key fields: `Return-Path` (envelope sender), `Reply-To` (where replies go), `Message-ID`, `Authentication-Results` (SPF, DKIM and DMARC verdicts), and the originating IP in the earliest `Received` header added by a trusted server.

```python
from email import message_from_string
from email.utils import parseaddr
raw = """Received: from mx1.company.example (10.0.0.25) by mail.company.example; Mon, 24 Nov 2026 06:12:41 +0000
Received: from mail.invoices-paypa1.com (91.215.85.17) by mx1.company.example with ESMTPS; Mon, 24 Nov 2026 06:12:40 +0000
Authentication-Results: mx1.company.example; spf=pass smtp.mailfrom=invoices-paypa1.com; dkim=none; dmarc=fail header.from=paypal.com
Return-Path: <bounce@invoices-paypa1.com>
From: "PayPal Billing" <billing@paypal.com>
Reply-To: <collections@invoices-paypa1.com>
To: ana@company.example
Subject: Overdue invoice
Message-ID: <20261124061238.1F2A@mail.invoices-paypa1.com>
Date: Mon, 24 Nov 2026 09:12:38 +0300

Please see the attached invoice."""
msg = message_from_string(raw)
print("route (oldest first):")
for hop in reversed(msg.get_all("Received")): print("  ", hop.split(";")[0])
from_dom = parseaddr(msg["From"])[1].split("@")[1]
findings = {
    "From domain": from_dom,
    "Return-Path domain": parseaddr(msg["Return-Path"])[1].split("@")[1],
    "Reply-To domain": parseaddr(msg["Reply-To"])[1].split("@")[1],
    "Message-ID domain": msg["Message-ID"].split("@")[1].rstrip(">"),
    "Authentication": msg["Authentication-Results"].split("; ", 1)[1],
}
for k, v in findings.items(): print(f"{k:20} {v}")
print("domains differ from From:", any(d != from_dom for d in list(findings.values())[1:4]))
```

```text
route (oldest first):
   from mail.invoices-paypa1.com (91.215.85.17) by mx1.company.example with ESMTPS
   from mx1.company.example (10.0.0.25) by mail.company.example
From domain          paypal.com
Return-Path domain   invoices-paypa1.com
Reply-To domain      invoices-paypa1.com
Message-ID domain    mail.invoices-paypa1.com
Authentication       spf=pass smtp.mailfrom=invoices-paypa1.com; dkim=none; dmarc=fail header.from=paypal.com
domains differ from From: True
```

The message **claims** to come from `paypal.com`, but its real path starts at `mail.invoices-paypa1.com` (91.215.85.17), its envelope sender, reply address and Message-ID all use the look-alike domain, and DMARC **failed** for the `paypal.com` From header. SPF "passed" only for the attacker's own domain, a reminder that a pass doesn't make a sender legitimate. Mailboxes are evidence too: collect them as PST/OST, mbox or via a provider export (Microsoft Purview, Google Vault) with hashes, and check server message traces.

## Browser history and downloads

Chromium browsers (Chrome, Edge, Brave) store history in an SQLite database called `History` in the user profile; Firefox uses `places.sqlite`. Chromium times are **WebKit timestamps**: microseconds since 1601-01-01 UTC. The example builds a small database with Chromium's table layout and queries it:

```python
import sqlite3, datetime as dt, os, tempfile
EPOCH = dt.datetime(1601, 1, 1, tzinfo=dt.timezone.utc)
wk = lambda s: int((dt.datetime.fromisoformat(s).replace(tzinfo=dt.timezone.utc) - EPOCH).total_seconds() * 1e6)
fromwk = lambda us: (EPOCH + dt.timedelta(microseconds=us)).strftime("%Y-%m-%d %H:%M:%S UTC")
db = sqlite3.connect(os.path.join(tempfile.mkdtemp(), "History"))
db.executescript("""CREATE TABLE urls (id INTEGER PRIMARY KEY, url TEXT, title TEXT, visit_count INTEGER, last_visit_time INTEGER);
CREATE TABLE visits (id INTEGER PRIMARY KEY, url INTEGER, visit_time INTEGER, transition INTEGER);
CREATE TABLE downloads (id INTEGER PRIMARY KEY, target_path TEXT, start_time INTEGER, received_bytes INTEGER, tab_url TEXT);
CREATE TABLE keyword_search_terms (keyword_id INTEGER, url_id INTEGER, term TEXT);""")
visits = [(1, "https://www.google.com/search?q=how+to+send+large+files+without+it+noticing", "how to send large files - Google Search", "2026-11-28 20:41:10"),
          (2, "https://winscp.net/eng/download.php", "WinSCP :: Download", "2026-11-29 13:45:02"),
          (3, "https://drive.example-share.com/upload", "Upload - ShareDrive", "2026-11-29 16:55:31"),
          (4, "https://mail.company.example/owa/", "Outlook", "2026-11-29 17:20:00")]
for i, url, title, t in visits:
    db.execute("INSERT INTO urls VALUES (?,?,?,?,?)", (i, url, title, 1, wk(t))); db.execute("INSERT INTO visits VALUES (NULL,?,?,805306368)", (i, wk(t)))
db.execute("INSERT INTO keyword_search_terms VALUES (2, 1, 'how to send large files without it noticing')")
db.execute("INSERT INTO downloads VALUES (1, 'C:\\Users\\ana\\Downloads\\WinSCP.exe', ?, 11534336, 'https://winscp.net/eng/download.php')", (wk("2026-11-29 13:45:40"),))

print("visits:")
for t, url, title in db.execute("SELECT v.visit_time, u.url, u.title FROM visits v JOIN urls u ON u.id = v.url ORDER BY v.visit_time"):
    print(f"  {fromwk(t)}  {title[:38]:38} {url[:55]}")
print("searches:", [r[0] for r in db.execute("SELECT term FROM keyword_search_terms")])
for path, start, size, src in db.execute("SELECT target_path, start_time, received_bytes, tab_url FROM downloads"):
    print(f"download: {fromwk(start)}  {path}  {size / 2**20:.1f} MiB  from {src}")
```

```text
visits:
  2026-11-28 20:41:10 UTC  how to send large files - Google Searc https://www.google.com/search?q=how+to+send+large+files
  2026-11-29 13:45:02 UTC  WinSCP :: Download                     https://winscp.net/eng/download.php
  2026-11-29 16:55:31 UTC  Upload - ShareDrive                    https://drive.example-share.com/upload
  2026-11-29 17:20:00 UTC  Outlook                                https://mail.company.example/owa/
searches: ['how to send large files without it noticing']
download: 2026-11-29 13:45:40 UTC  C:\Users\ana\Downloads\WinSCP.exe  11.0 MiB  from https://winscp.net/eng/download.php
```

In order: a search about sending large files unnoticed, downloading WinSCP, then visiting a file-sharing upload page, the same afternoon WinSCP ran (lesson 3.1). Browser evidence shows intent and actions, but remember: a visit doesn't prove what was uploaded; corroborate with proxy logs, the cloud service's records (via legal process) and file access artefacts. Also check other profiles and browsers, private browsing (which leaves fewer traces, though DNS caches, memory and network logs may remain), cookies, cache, session restore files and synced history.

## Common mistakes

- **Reading Received headers top-down** or trusting the From line.
- **Treating SPF pass as legitimacy.**
- **Converting WebKit or FILETIME times incorrectly.**
- **Examining only one browser or profile.**
- **Overstating a visit as proof of an upload.**

## Try it

An executive's assistant says they received an email "from the CEO" asking for urgent gift-card purchases. How do you determine where it really came from?

Possible answer: obtain the original message with full headers (export from the mailbox or the mail system's message trace, not a forward); read `Received` headers bottom-up to find the first external server and IP; compare From, Return-Path, Reply-To and Message-ID domains; check `Authentication-Results` for SPF, DKIM and DMARC; look up the sending IP and domain registration date; check whether the CEO's real account sent it (sign-in logs, sent items, message trace) to distinguish spoofing or look-alike domains from a compromised account.

## Summary

- Read email headers bottom-up; compare From, Return-Path, Reply-To and Message-ID domains and check SPF, DKIM and DMARC.
- Browser databases (Chromium History, Firefox places.sqlite) record visits, searches and downloads with precise WebKit or Unix-microsecond times.
- Email and browser evidence shows how incidents start and what users intended; corroborate with server, proxy and cloud records.

## Key terms

- **Received header:** A line added by each mail server a message passes through.
- **SPF / DKIM / DMARC:** Email sender authentication mechanisms.
- **Look-alike domain:** A domain made to resemble a legitimate one.
- **WebKit timestamp:** Microseconds since 1601-01-01 UTC, used by Chromium.
- **places.sqlite:** Firefox's history and bookmarks database.
