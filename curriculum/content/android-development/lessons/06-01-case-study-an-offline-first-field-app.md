---
title: "Case study: an offline-first field app"
module: 6
position: 1
minutes: 45
objectives:
  - Design an offline-first app
  - Sync data reliably
  - Measure the results
skills: [android-app-architecture, android-data-quality-release]
sources:
  - title: "Android Developers: Build an offline-first app"
    url: https://developer.android.com/topic/architecture/data-layer/offline-first
  - title: "Android Developers: Now in Android sample app"
    url: https://github.com/android/nowinandroid
  - title: "Kleppmann et al.: Local-first software (2019)"
    url: https://www.inkandswitch.com/local-first/
---

## Why this matters

Many important apps are used where networks are bad: inspectors in basements, farmers in fields, health workers in villages, technicians in plant rooms. If the app needs a connection for every tap, work stops. **Offline-first** apps read and write local data first and sync with the server when they can. That's harder than it sounds: sync must survive app restarts, avoid duplicates, and decide what happens when two people edit the same record. This case study (a fictional company with realistic numbers) brings together Room, repositories, WorkManager, networking and testing.

## The situation

A building-inspection company has 80 inspectors visiting sites with patchy coverage. The old app was a thin web view: inspections failed to save in basements, inspectors wrote on paper and retyped in the evening, and about 1 in 20 inspections had transcription errors. The goal: complete inspections fully offline, with photos, and sync reliably.

## The architecture

- **Room is the source of truth**: screens observe Room flows; the network only updates Room.
- **Outbox**: every local change (create inspection, edit field, attach photo) is written to Room together with an outbox entry in one transaction.
- **SyncWorker** (WorkManager, unique work, network constraint, exponential backoff) pushes outbox entries in order with idempotency keys, then pulls server changes since the last sync token.
- **Photos**: saved as files, compressed, uploaded by a separate worker on unmetered networks or when the user requests it.
- **Conflicts**: per-field merging using timestamps from the server's perspective (last writer wins per field), with a "needs review" flag when both sides changed the same field.
- **UI**: a small sync status ("All changes saved on this device · 3 waiting to upload") and no blocking spinners.

## Sync in action

The example models two inspectors editing the same inspection while offline, then syncing, comparing whole-record last-write-wins with per-field merging:

```kotlin
data class Inspection(val id: Int, val fields: Map<String, String>, val updated: Map<String, Long>)
data class Change(val field: String, val value: String, val at: Long, val by: String)

fun applyLocal(i: Inspection, c: Change) = i.copy(fields = i.fields + (c.field to c.value), updated = i.updated + (c.field to c.at))

fun mergeWholeRecord(server: Inspection, incoming: Inspection): Inspection =
    if ((incoming.updated.values.maxOrNull() ?: 0) >= (server.updated.values.maxOrNull() ?: 0)) incoming else server

fun mergePerField(base: Inspection, server: Inspection, incoming: Inspection, conflicts: MutableList<String>): Inspection {
    val out = server.fields.toMutableMap(); val times = server.updated.toMutableMap()
    for ((f, v) in incoming.fields) {
        val changedHere = incoming.updated[f] != base.updated[f]; val changedThere = server.updated[f] != base.updated[f]
        if (changedHere && changedThere && server.fields[f] != v) conflicts += "$f: '${server.fields[f]}' vs '$v' (kept the later, flagged for review)"
        if (changedHere && (incoming.updated[f] ?: 0) > (times[f] ?: 0)) { out[f] = v; times[f] = incoming.updated[f]!! }
    }
    return Inspection(base.id, out, times)
}

fun main() {
    val base = Inspection(7, mapOf("roof" to "not checked", "fire exits" to "not checked", "notes" to ""), mapOf("roof" to 0L, "fire exits" to 0L, "notes" to 0L))
    val ana = listOf(Change("roof", "minor damage", 100, "Ana"), Change("notes", "gutter loose", 130, "Ana"))
    val ben = listOf(Change("fire exits", "blocked by pallets", 110, "Ben"), Change("notes", "exit sign broken", 120, "Ben"))
    val anaCopy = ana.fold(base, ::applyLocal); val benCopy = ben.fold(base, ::applyLocal)
    val serverAfterBen = benCopy                                                   // Ben syncs first
    println("whole-record last-write-wins: ${mergeWholeRecord(serverAfterBen, anaCopy).fields}")
    val conflicts = mutableListOf<String>()
    println("per-field merge:              ${mergePerField(base, serverAfterBen, anaCopy, conflicts).fields}")
    conflicts.forEach { println("  needs review -> $it") }

    val outbox = ArrayDeque(ana.map { "${it.by}:${it.field}@${it.at}" }); val delivered = mutableSetOf<String>(); var attempts = 0
    while (outbox.isNotEmpty()) {
        val op = outbox.first(); attempts++
        val networkOk = attempts !in 2..3                                          // two failed attempts in the basement
        if (!networkOk) { println("  attempt $attempts: no network, '$op' stays in the outbox"); continue }
        delivered += op; outbox.removeFirst()                                      // server deduplicates by idempotency key
        println("  attempt $attempts: delivered '$op'")
    }
    println("outbox empty after $attempts attempts; delivered ${delivered.size} operations exactly once")
}
```

```text
whole-record last-write-wins: {roof=minor damage, fire exits=not checked, notes=gutter loose}
per-field merge:              {roof=minor damage, fire exits=blocked by pallets, notes=gutter loose}
  needs review -> notes: 'exit sign broken' vs 'gutter loose' (kept the later, flagged for review)
  attempt 1: delivered 'Ana:roof@100'
  attempt 2: no network, 'Ana:notes@130' stays in the outbox
  attempt 3: no network, 'Ana:notes@130' stays in the outbox
  attempt 4: delivered 'Ana:notes@130'
outbox empty after 4 attempts; delivered 2 operations exactly once
```

Whole-record last-write-wins silently throws away Ben's finding about blocked fire exits, a safety problem, just because Ana's copy was saved later. Per-field merging keeps both inspectors' independent changes and flags the one field both edited (the notes) for review instead of losing it quietly. The outbox keeps operations through failed attempts and delivers each exactly once, thanks to idempotency keys on the server.

## Results after the rollout

| Measure | Before (web view) | After (offline-first) |
|---|---|---|
| Inspections lost or re-entered | about 8% | under 0.5% |
| Transcription errors | about 5% | about 1% (photos and structured fields) |
| Time from visit to report | 1–2 days | same day for 90% |
| Crash-free sessions | 97.1% | 99.6% |

The team tracked these through analytics events, Play Console vitals and the server's error logs during a staged rollout.

## Lessons learned

- Test sync with flaky networks (network throttling in the emulator, airplane-mode scripts) and process death in the middle of a sync.
- Show sync state honestly; inspectors trusted the app once they could see "saved on this device".
- Keep conflict rules simple and visible; humans review real conflicts.
- Limit photo sizes and upload in the background; storage filled up on old devices before compression was added.

## Common mistakes

- **Network as the source of truth**, with local caching as an afterthought.
- **Syncing from the ViewModel** (stops when the screen closes).
- **Whole-record overwrites** losing independent edits.
- **No idempotency**, creating duplicates on retries.
- **Hidden sync state**, so users don't trust the app.

## Try it

A field-sales app lets salespeople create orders offline. Two salespeople sometimes sell the last units of the same product while offline. How should sync handle it?

Possible answer: treat orders as append-only operations rather than edits to a shared stock record: each offline order is queued with an idempotency key; the server is the authority on stock and accepts orders in arrival order; if stock is insufficient, the later order is marked "back-ordered" or "needs confirmation" and the salesperson is notified after sync with options (partial delivery, substitute, later date); the app shows stock as "last known" with a timestamp and warns when it's low, so salespeople can set expectations.

## Summary

- Offline-first apps make the local database the source of truth and sync in the background with WorkManager.
- An outbox with idempotency keys delivers changes reliably; per-field merging with review flags avoids silent data loss.
- Measure lost work, errors and crash-free sessions, and show users their data's sync state.

## Key terms

- **Offline-first:** Designing apps to work fully with local data and sync later.
- **Outbox:** A queue of local changes waiting to be sent to the server.
- **Sync token:** A marker the server uses to send only changes since the last sync.
- **Last-write-wins:** A conflict rule keeping the most recent change.
- **Per-field merge:** Resolving conflicts field by field instead of per record.
