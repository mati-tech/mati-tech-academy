---
title: Automation at scale
module: 5
position: 2
minutes: 35
objectives:
  - Automate repetitive endpoint tasks
  - Use APIs such as Microsoft Graph
  - Make automation safe and auditable
skills: [endpoint-provisioning-configuration]
sources:
  - title: "Microsoft Graph: Intune API overview"
    url: https://learn.microsoft.com/en-us/graph/api/resources/intune-graph-overview
  - title: "Microsoft Graph: paging"
    url: https://learn.microsoft.com/en-us/graph/paging
  - title: "Microsoft Graph: throttling guidance"
    url: https://learn.microsoft.com/en-us/graph/throttling
---

## Why this matters

Clicking through a console is fine for one device; for 3,000 it's slow and error-prone. Endpoint management tools expose **APIs** that let you automate reports, bulk actions (rename, sync, retire), onboarding steps, and **configuration as code** (policies exported, version-controlled and deployed through pipelines). Automation also makes work repeatable and auditable, provided it's built carefully, because a bug in a script can now affect the whole fleet.

## What to automate

- **Reports** joining several systems (inventory reconciliation, lesson 1.2).
- **Hygiene**: tag or retire devices stale for 90+ days (after notifying owners), clean up duplicate records.
- **Bulk actions**: sync policies, rotate BitLocker keys, assign primary users, rename devices to a standard.
- **Lifecycle workflows**: leaver process triggers wipe/retire and asset return; new hire triggers group membership and app assignment.
- **Configuration as code**: export policies to JSON in Git, review changes in pull requests, deploy with a pipeline (tools such as Microsoft365DSC, IntuneCD, Terraform providers).
- **Alerts**: notify when compliance drops or provisioning failures spike.

## Calling the API

Intune and Entra ID are managed through **Microsoft Graph** (REST, JSON, OAuth 2.0). A script authenticates as an **app registration** with only the permissions it needs (for example `DeviceManagementManagedDevices.Read.All`), ideally with a **certificate** or a **managed identity** rather than a client secret. A request like:

```text
GET https://graph.microsoft.com/v1.0/deviceManagement/managedDevices?$select=deviceName,serialNumber,lastSyncDateTime,complianceState&$filter=operatingSystem eq 'Windows'
```

returns devices one page at a time with an `@odata.nextLink` to the next page, and may return **429 Too Many Requests** with a `Retry-After` header when you call too fast. Other tools (Jamf Pro API, Workspace ONE, Kaspersky Security Center's API, ManageEngine) follow similar patterns.

## Robust client logic

The logic below (pagination, throttling with backoff, and a dry-run safety switch) is what makes fleet automation dependable. It runs against a fake API here so you can see the behaviour; in real scripts the `fake_get` function would be an HTTP call with your token:

```python
import time

DEVICES = [{"id": f"d{i:04d}", "deviceName": f"PC-{i:04d}", "lastSyncDays": (i * 37) % 200} for i in range(1, 251)]
calls = {"n": 0}

def fake_get(url):
    """Pretend Graph endpoint: pages of 100, and throttles every 3rd call."""
    calls["n"] += 1
    if calls["n"] % 3 == 0:
        return 429, {"Retry-After": "1"}, None
    start = int(url.split("skip=")[1]) if "skip=" in url else 0
    page = DEVICES[start:start + 100]
    body = {"value": page}
    if start + 100 < len(DEVICES):
        body["@odata.nextLink"] = f"https://graph.example/managedDevices?skip={start + 100}"
    return 200, {}, body

def get_all(url, max_retries=5):
    items, retries_used = [], 0
    while url:
        for attempt in range(max_retries):
            status, headers, body = fake_get(url)
            if status == 429:
                wait = int(headers.get("Retry-After", 2 ** attempt))
                retries_used += 1
                time.sleep(wait * 0.01)                     # scaled down for the demo; real code waits the full time
                continue
            break
        else:
            raise RuntimeError("gave up after repeated throttling")
        items += body["value"]
        url = body.get("@odata.nextLink")
    return items, retries_used

devices, retries = get_all("https://graph.example/managedDevices")
print(f"fetched {len(devices)} devices in {calls['n']} calls ({retries} throttled and retried)")

stale = [d for d in devices if d["lastSyncDays"] > 90]
DRY_RUN = True
MAX_ACTIONS = 25                                            # safety limit: refuse to act on suspiciously many devices
print(f"stale > 90 days: {len(stale)} devices")
if len(stale) > MAX_ACTIONS:
    print(f"refusing to retire {len(stale)} devices (limit {MAX_ACTIONS}); review the list or raise the limit with approval")
else:
    for d in stale:
        print(("WOULD retire " if DRY_RUN else "retiring ") + d["deviceName"])
```

```text
fetched 250 devices in 4 calls (1 throttled and retried)
stale > 90 days: 136 devices
refusing to retire 136 devices (limit 25); review the list or raise the limit with approval
```

The safety limit did its job: 136 of 250 devices looking stale is suspicious (perhaps a sync problem, not real staleness), so the script stops instead of retiring a large part of the fleet. That's the kind of guard that turns a bad day into a non-event.

## Safety and auditability

- **Least-privilege permissions** for each automation identity; separate read-only reporting apps from those that can change or wipe devices.
- **Dry-run by default**, explicit flag to act, and **limits** on how many devices an action may touch.
- **Idempotency** (lesson 2.2) and **logging** every action with who/what/when/why to a central log.
- **Secrets** in a vault (Azure Key Vault, HashiCorp Vault) or certificate-based auth; never in scripts or repositories.
- **Version control and review** for scripts and configuration-as-code; run from a controlled pipeline or automation account, not laptops.
- **Approvals** for destructive actions (wipe, retire) and notifications to owners first.

## Common mistakes

- **Ignoring pagination**, so reports silently include only the first 100 or 1,000 devices.
- **Retrying instantly** on throttling, making it worse.
- **Global admin credentials** in automation.
- **Destructive scripts without dry-run or limits.**
- **Automation nobody owns**, failing silently for months.

## Try it

You want to automatically retire devices not seen for 120 days. Design the workflow safely.

Possible answer: a scheduled job with a read-only identity produces the candidate list (checking MDM, EDR and directory last-seen, because one source may be wrong); owners and managers are notified with 14 days to respond; a second job with a separate, limited identity retires only devices still stale after the notice period, in dry-run first, with a cap per run (for example 50) and a log entry and ticket per device; exclusions for devices in long-term storage or on approved leave; monthly review of results.

## Summary

- Automate reports, hygiene, bulk actions, lifecycle workflows, configuration as code and alerts through APIs such as Microsoft Graph.
- Handle pagination and throttling (Retry-After, backoff) correctly; use least-privilege identities with certificates or managed identities.
- Make automation safe: dry-run defaults, limits, idempotency, logging, vaulted secrets, version control, approvals and clear ownership.

## Key terms

- **API:** An interface for programs to manage a service.
- **Microsoft Graph:** Microsoft's API for Microsoft 365, Entra ID and Intune.
- **Pagination:** Returning results in pages with a link to the next page.
- **Throttling:** The service limiting request rates (HTTP 429).
- **Dry run:** Running a script to show what it would do without doing it.
- **Configuration as code:** Managing settings as version-controlled files.
