---
title: Search, email and the cloud
module: 4
position: 2
minutes: 25
objectives:
  - Use search operators to find information faster
  - Judge whether a source is trustworthy
  - Use email fields (To, Cc, Bcc) and attachments properly
  - Store and share files in the cloud with the right permissions
skills: [internet-basics]
sources:
  - title: "Google Search Help: Refine Google searches"
    url: https://support.google.com/websearch/answer/2466433
  - title: "Wikipedia: Cloud storage"
    url: https://en.wikipedia.org/wiki/Cloud_storage
---

## Why this matters

Finding good information quickly is one of the most valuable skills in tech: professionals search documentation and error messages all day. Email and cloud storage are how you'll hand in work, collaborate with teammates and talk to clients.

## Searching well

Start with a few **specific keywords**, not a full question: `python install windows` works better than "how can I get python on my computer please". Then add **search operators** to narrow the results:

| Operator | What it does | Example |
| --- | --- | --- |
| `"…"` | Exact phrase | `"permission denied"` |
| `-` | Exclude a word | `jaguar speed -car` |
| `site:` | Only one website | `site:developer.mozilla.org css grid` |
| `filetype:` | Only one file type | `networking basics filetype:pdf` |
| `after:` / `before:` | Pages updated after or before a date | `python release after:2025` |

There is no space between the operator and the word (`site:wikipedia.org`, not `site: wikipedia.org`).

> [!TIP]
> When a program shows an error, copy the exact error message into the search box inside quotation marks. Someone has almost always had the same problem.

### Is this source trustworthy?

Before you rely on a page, check:

- **Who wrote it?** Official documentation and recognised organisations beat anonymous posts.
- **When?** Tech changes fast. An answer from many years ago may be outdated.
- **Can you confirm it?** Important facts should appear in more than one good source.
- **Why does it exist?** Is it informing you, or trying to sell you something?

## Email

| Field | Use it for |
| --- | --- |
| **To** | The people who need to read and act on the message |
| **Cc** | People who should be informed, but needn't act |
| **Bcc** | Recipients hidden from everyone else: use it when emailing many people who don't know each other |
| **Subject** | A short summary: `Homework 3: networking quiz answers` |

Good habits:

- Write a clear subject and get to the point in the first sentence.
- Use **Reply** to answer the sender; use **Reply all** only when everyone needs your answer.
- **Attachments** have size limits. For large files, share a cloud link instead.
- Treat unexpected attachments and links with suspicion, even from people you know (more on this in the next lesson).

## The cloud

**Cloud storage** keeps your files on a provider's servers on the internet, for example Google Drive, Microsoft OneDrive, iCloud Drive, Dropbox or Yandex Disk. Your files are available on any device, and if your laptop breaks, they're still there.

- **Sync:** a folder on your computer is kept identical to your cloud folder. Change a file on one device and it updates everywhere.
- **Sharing:** instead of attaching a file, send a link and choose what the other person may do:

| Permission | The other person can |
| --- | --- |
| Viewer | Read only |
| Commenter | Read and add comments |
| Editor | Change the file |

> [!WARNING]
> "Anyone with the link" means exactly that: if the link is forwarded, anyone can open the file. For anything private, share with specific people's email addresses instead.

## Example: handing in a group project

1. Your group keeps the project in a shared cloud folder; everyone is an **Editor**.
2. You email the teacher: **To** the teacher, **Cc** your teammates, subject `Group 4: final project`.
3. Instead of a 200 MB attachment, you include a link to the folder with **Viewer** permission for the teacher.

## Try it

1. Search for the official Python documentation using `site:` so that only python.org results appear.
2. Find a PDF about computer networking using `filetype:pdf`.
3. Open your cloud storage, share a test file with one person as Viewer, then remove their access.

## Summary

- Use specific keywords and operators such as quotes, `-`, `site:` and `filetype:`.
- Check who wrote a source, when, and whether others confirm it.
- To for action, Cc for information, Bcc for hidden recipients.
- Cloud storage syncs files across devices; share links with the smallest permission needed.

## Key terms

- **Search operator:** A symbol or word that narrows a search, like `site:` or quotation marks.
- **Bcc:** Blind carbon copy: recipients the others can't see.
- **Cloud storage:** Keeping files on a provider's servers, available from any device.
- **Sync:** Keeping files identical on several devices automatically.
