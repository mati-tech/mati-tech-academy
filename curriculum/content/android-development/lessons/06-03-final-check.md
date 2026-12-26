---
title: Final check
module: 6
position: 3
minutes: 40
objectives:
  - Review the main ideas of the whole course
  - Plan an Android app
  - Show the course outcomes in a final quiz
skills: [android-ui-development, android-app-architecture, android-data-quality-release]
sources:
  - title: "Android Developers: Guide to app architecture"
    url: https://developer.android.com/topic/architecture
  - title: "Android Developers: Jetpack Compose"
    url: https://developer.android.com/develop/ui/compose
  - title: "Android Developers: Core app quality guidelines"
    url: https://developer.android.com/docs/quality-guidelines/core-app-quality
---

## Why this matters

You've built up a modern Android toolkit: the platform and API levels, Kotlin, Gradle, Compose UIs with hoisted state and adaptive navigation, lifecycles and process death, ViewModels and repositories, coroutines and Flow, Room migrations, resilient networking, WorkManager, tests, performance, security and the Play release process. This lesson ties them into a project plan and ends with the final quiz.

## The course in one page

| Module | Key ideas |
|---|---|
| 1. Foundations | Platform layers and sandbox; minSdk, targetSdk and compileSdk; Kotlin null safety, data classes and sealed types; Gradle, version catalogs, R8 |
| 2. User interfaces | Composables, modifiers, Material 3 and previews; state hoisting, stability and recomposition; type-safe navigation, back stacks and window size classes |
| 3. Architecture | Lifecycle, configuration changes and process death; layered architecture with ViewModels, repositories and DI; coroutines, cancellation and Flow operators |
| 4. Data | Room entities, DAOs, migrations and indexes; Retrofit, DTOs, backoff and idempotency; WorkManager constraints and backoff |
| 5. Quality | Unit tests with fakes, coroutine and Compose tests; jank, start-up, baseline profiles and leaks; permissions, manifest audits, Keystore encryption |
| 6. Practice | Offline-first sync with an outbox and per-field merging; release builds, testing tracks and staged rollouts |

## Worked example: a project plan

**Situation:** a public library wants an Android app for searching the catalogue, reserving books, showing loans with due dates, and reminding members before books are due, usable offline at least for loans.

1. **Users and scope**: members of all ages, many on older phones; accessibility (TalkBack, large fonts) required; minSdk chosen from the library's analytics (for example 26), target API 36.
2. **Architecture**: single activity, Compose with Material 3, type-safe navigation (search, book detail, loans, account); ViewModels with `StateFlow` UI state; repositories over Room and the library's REST API; Hilt for DI.
3. **Data**: Room caches loans and reservations (source of truth for those screens) and recent searches; DataStore for settings; Retrofit with kotlinx.serialization, retries with backoff and idempotent reservation requests.
4. **Background**: a daily WorkManager job refreshes loans and schedules reminder notifications (with the notification permission requested when the user enables reminders).
5. **Adaptive UI**: list-detail on tablets and foldables; the catalogue search with debounce and `flatMapLatest`.
6. **Quality**: unit tests for ViewModels and mappers, Room migration tests, Compose UI tests for key flows, a baseline profile, Macrobenchmark on a low-end device, LeakCanary in debug, a manifest and permission review.
7. **Release**: closed test with library staff, staged rollout, monitoring of Android vitals and reviews; measures: active members, reservations made in the app, crash-free sessions.

## Common mistakes

- **Starting without a data and offline strategy.**
- **One giant ViewModel or module.**
- **Skipping tests for migrations and sync.**
- **Asking for permissions up front.**
- **Releasing without staged rollout and monitoring.**

## Try it

In six lines, plan an Android app for a gym's class bookings.

Possible answer: (1) scope: browse the timetable, book and cancel classes, waitlist, reminders, membership card (QR code) available offline; (2) architecture: Compose, ViewModels with StateFlow, repositories over Room and the gym's API, Hilt; (3) data: Room for the timetable cache, bookings and the card; idempotent booking requests with backoff; conflict handling when a class fills up (waitlist state); (4) background: WorkManager to refresh the timetable and schedule reminders, notification permission when reminders are enabled; (5) quality: tests for booking logic and ViewModels, Compose tests, baseline profile, accessibility checks; (6) release: closed test with staff and members, staged rollout, vitals and booking-completion metrics.

## Where to go next

- Courses here: Object-Oriented Design, SQL and Database Fundamentals, Web APIs with Python and FastAPI (build your app's backend), Software Testing Fundamentals, Test Automation, Secure Coding and Application Security.
- Practice: the official Android Basics with Compose course and codelabs; study the Now in Android sample app's architecture; publish a small app on Google Play; contribute to an open-source Android app.
- Reading: the Android architecture guide, the Compose documentation, *Kotlin Coroutines: Deep Dive* (Moskała), the OWASP Mobile Application Security guide.

## Summary

- Modern Android apps are written in Kotlin with Compose, structured in UI and data layers with ViewModels, repositories, coroutines and Flow.
- Local-first data with Room, resilient networking and WorkManager make apps reliable; lifecycle awareness prevents lost state and leaks.
- Tests, performance measurement, security reviews and staged releases keep quality high in users' hands.

## Key terms

- **Single-activity architecture:** One activity hosting all screens as composables.
- **Single source of truth:** One owner for each piece of data.
- **Release track:** A Play Console channel for internal, closed, open or production releases.
- **Crash-free sessions:** The share of sessions without a crash.
- **Core app quality:** Google's guidelines for app quality across devices.
