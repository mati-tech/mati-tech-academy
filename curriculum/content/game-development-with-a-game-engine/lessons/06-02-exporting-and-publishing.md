---
title: Exporting and publishing
module: 6
position: 2
minutes: 30
objectives:
  - Export for desktop, web and Android
  - Publish on itch.io and other stores
  - Plan updates and community
skills: [game-design-production]
sources:
  - title: "Godot docs: exporting projects"
    url: https://docs.godotengine.org/en/stable/tutorials/export/exporting_projects.html
  - title: "Godot docs: exporting for the web"
    url: https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_web.html
  - title: "itch.io creator FAQ"
    url: https://itch.io/docs/creators/faq
---

## Why this matters

A game nobody can play doesn't count. Finishing and publishing teaches lessons you can't learn otherwise: packaging, store pages, player feedback, bug reports, and the motivation of seeing people play your game. Small, finished, published games are also the best portfolio for a game development job.

## Exporting from Godot

1. Install **export templates** (Editor → Manage Export Templates) matching your Godot version.
2. Add presets in **Project → Export**: Windows, Linux, macOS, Web, Android, iOS.
3. Configure each: icon, name, version, which resources to include, texture compression (ETC2/ASTC for mobile), and **release** (not debug) builds.
4. Export and **test the exported build** on real target devices.

Platform notes:

- **Web (HTML5)**: playable in the browser on itch.io and similar, with a big discovery advantage. Godot 4 web exports need specific browser features (WebAssembly, WebGL 2; single-threaded export avoids cross-origin isolation requirements). Keep downloads small and test in several browsers.
- **Android**: needs the Android SDK, a Java JDK and a signing key (keystore); publish an AAB to Google Play or APKs to RuStore and other stores. Design for touch and many screen sizes.
- **iOS and macOS**: need a Mac, Xcode and Apple developer accounts for signing and notarisation.
- **Desktop**: zip the executable and `.pck`, or embed the pack into the executable.

## Publishing

| Platform | Notes |
|---|---|
| **itch.io** | Free, indie-friendly, web and downloadable builds, pay-what-you-want; ideal first release and game jams |
| **Steam** | Large audience; fee per game; store page and wishlists weeks or months before launch |
| **Google Play / RuStore / App Store** | Mobile audiences; review processes, age ratings, privacy policies |
| **VK Play, Epic, GOG, consoles** | Further options with their own requirements |

A good **store page** has a clear title and short pitch, a GIF or trailer showing gameplay in the first seconds, screenshots, tags, controls and system requirements. Use the `butler` tool to upload builds to itch.io from scripts or CI.

## Before you release

- A **release checklist**: final build tested on each platform, saves working across versions, settings menu, credits and licences (Godot's MIT licence notice and any assets' licences), no debug keys left enabled, crash-free first 10 minutes.
- **Legal and privacy**: if you collect analytics or have accounts, a privacy policy (GDPR; for Russian users, 152-FZ), age ratings, and asset licences you're allowed to use commercially.
- **Versioning**: semantic version numbers and changelogs.

## After release

- Collect feedback (comments, Discord or Telegram community, crash reports, analytics if consented).
- Ship **small updates** fixing the biggest problems first; keep saves compatible (lesson 5.2).
- Join **game jams** (Ludum Dare, GMTK, Global Game Jam) to practise finishing games quickly and get feedback.

## Common mistakes

- **Never exporting until the end**, then discovering platform problems.
- **Debug builds** shipped to players.
- **Unlicensed assets** (music and art from the internet without permission).
- **Store pages without gameplay footage.**
- **Abandoning a game** after release without fixing obvious bugs.

## Try it

Write a release checklist for publishing a small web game on itch.io.

Possible answer: export a release web build and test it in Chrome, Firefox and on a phone; check the download size and loading screen; confirm saving works in the browser (user:// maps to browser storage) or explain that progress isn't kept; set the embed size and enable fullscreen; write the description, controls and credits (including Godot's licence and asset licences); add a gameplay GIF and screenshots; upload with butler; ask three friends to play the live page before announcing it.

## Summary

- Install export templates, configure presets per platform and test release builds on real devices.
- Publish first on itch.io (web builds are easy to try), then consider Steam, mobile stores and others with strong store pages.
- Use a release checklist covering testing, licences and privacy, then gather feedback and ship updates.

## Key terms

- **Export template:** Prebuilt engine binaries used to export games.
- **Export preset:** Platform-specific export settings.
- **Release build:** An optimised build without debug features.
- **Store page:** The public page describing a game in a store.
- **Game jam:** An event to make a game in a short time.
