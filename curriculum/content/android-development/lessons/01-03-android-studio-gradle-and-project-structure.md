---
title: Android Studio, Gradle and project structure
module: 1
position: 3
minutes: 40
objectives:
  - Navigate an Android project
  - Configure Gradle builds and dependencies
  - Run and debug on devices
skills: [android-ui-development, android-data-quality-release]
sources:
  - title: "Android Developers: Configure your build"
    url: https://developer.android.com/build
  - title: "Gradle: Version catalogs"
    url: https://docs.gradle.org/current/userguide/version_catalogs.html
  - title: "Android Developers: Debug your app"
    url: https://developer.android.com/studio/debug
---

## Why this matters

An Android app is more than Kotlin files: it's a Gradle build with modules, plug-ins, dependencies, build types and signing, resources, a manifest and generated code. When builds break ("duplicate class", "minSdk mismatch", "R8 removed my class"), developers who understand the project structure fix them in minutes; others lose days. Android Studio's tools (emulator, debugger, Logcat, Layout Inspector, profilers) are also where most of your working hours are spent.

## Project structure

```text
MyApp/
  settings.gradle.kts        # which modules exist, where plug-ins and dependencies come from
  build.gradle.kts           # project-level plug-in declarations
  gradle/libs.versions.toml  # version catalog: versions, libraries and plug-ins in one place
  app/
    build.gradle.kts         # the app module: android { }, dependencies { }
    src/main/AndroidManifest.xml
    src/main/java/...        # Kotlin sources (the folder is called java by convention)
    src/main/res/            # resources: strings, drawables, themes, mipmap icons
    src/test/                # local unit tests (JVM)
    src/androidTest/         # instrumented tests (device or emulator)
```

Larger apps split into modules (`:core:data`, `:feature:orders`) to speed up builds and enforce boundaries.

## The app module's build file

```kotlin
plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.android)
    alias(libs.plugins.kotlin.compose)
}
android {
    namespace = "com.example.shoppinglist"
    compileSdk = 36
    defaultConfig {
        applicationId = "com.example.shoppinglist"
        minSdk = 26
        targetSdk = 36
        versionCode = 12
        versionName = "1.3.0"
    }
    buildTypes {
        release {
            isMinifyEnabled = true                       // R8 shrinks and optimises code
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
        }
    }
    buildFeatures { compose = true }
}
dependencies {
    implementation(platform(libs.androidx.compose.bom))  // the BOM keeps Compose library versions compatible
    implementation(libs.androidx.compose.material3)
    implementation(libs.androidx.lifecycle.viewmodel.compose)
    testImplementation(libs.junit)
}
```

Key ideas: **build types** (debug, release) and **product flavors** (free, paid; staging, production) combine into **build variants**; `versionCode` must increase for every Play upload; **R8** shrinks release builds and may need keep rules for reflection-based code.

## Checking dependencies

Dependency problems are among the most common build failures. The example parses a version catalog (TOML, as Gradle uses) and flags risky patterns: dynamic versions, libraries that bypass the catalog's version references, and duplicate coordinates:

```python
import tomllib
catalog = tomllib.loads('''
[versions]
kotlin = "2.2.0"
lifecycle = "2.9.2"
room = "2.7.2"
[libraries]
androidx-compose-bom = { group = "androidx.compose", name = "compose-bom", version = "2025.08.00" }
androidx-lifecycle-viewmodel-compose = { module = "androidx.lifecycle:lifecycle-viewmodel-compose", version.ref = "lifecycle" }
androidx-lifecycle-runtime = { module = "androidx.lifecycle:lifecycle-runtime-ktx", version = "2.8.0" }
room-runtime = { module = "androidx.room:room-runtime", version.ref = "room" }
room-ktx = { module = "androidx.room:room-ktx", version.ref = "room" }
gson = { module = "com.google.code.gson:gson", version = "2.+" }
room-runtime-old = { module = "androidx.room:room-runtime", version = "2.5.0" }
''')
versions = catalog["versions"]; seen = {}
for alias, lib in catalog["libraries"].items():
    coord = lib.get("module") or f"{lib['group']}:{lib['name']}"
    v = lib.get("version")
    resolved = versions[v["ref"]] if isinstance(v, dict) else v
    issues = []
    if resolved and "+" in resolved: issues.append("dynamic version: builds are not reproducible")
    if coord.startswith("androidx.lifecycle") and isinstance(v, str): issues.append("hard-coded version; other lifecycle libraries use version.ref")
    if coord in seen: issues.append(f"duplicate of '{seen[coord]}' with a different version")
    seen.setdefault(coord, alias)
    print(f"{alias:38} {coord}:{resolved:12} {'; '.join(issues) or 'ok'}")
```

```text
androidx-compose-bom                   androidx.compose:compose-bom:2025.08.00   ok
androidx-lifecycle-viewmodel-compose   androidx.lifecycle:lifecycle-viewmodel-compose:2.9.2        ok
androidx-lifecycle-runtime             androidx.lifecycle:lifecycle-runtime-ktx:2.8.0        hard-coded version; other lifecycle libraries use version.ref
room-runtime                           androidx.room:room-runtime:2.7.2        ok
room-ktx                               androidx.room:room-ktx:2.7.2        ok
gson                                   com.google.code.gson:gson:2.+          dynamic version: builds are not reproducible
room-runtime-old                       androidx.room:room-runtime:2.5.0        duplicate of 'room-runtime' with a different version
```

The script finds a dynamic `2.+` version (a new release can silently change or break the build), a lifecycle library pinned separately from its siblings (mismatched lifecycle versions are a classic cause of runtime crashes), and the same Room library declared twice with different versions. Gradle would pick one version, but which one depends on resolution rules, so make it explicit. Android Studio's dependency inspections and `./gradlew :app:dependencies` show what's actually resolved.

## Running and debugging

- **Emulator** images for phones, tablets, foldables and different API levels; **physical devices** over USB or wireless debugging (enable Developer options).
- **Logcat** for logs (filter by package and level); **breakpoints** and the debugger (evaluate expressions, conditional breakpoints); **Layout Inspector** for Compose hierarchies and recomposition counts; **App Inspection** for databases, network and background work.
- **Apply Changes** and Compose **Live Edit** for fast iteration.

## Common mistakes

- **Dynamic dependency versions.**
- **Editing generated files** or committing `local.properties` (machine-specific paths).
- **Forgetting to increase `versionCode`.**
- **Release builds never tested** (R8 issues found by users).
- **Only one emulator configuration.**

## Try it

After adding a library, the release build crashes at start-up with `ClassNotFoundException`, but the debug build works. What's happening and how do you fix it?

Possible answer: R8 (enabled for release) removed or renamed classes the library loads by reflection (for example serialisation models or classes referenced only in configuration); check whether the library ships consumer keep rules or documents rules to add, add `-keep` rules for the affected classes in `proguard-rules.pro` (or use the library's annotations), rebuild, and test the release build regularly (and in CI) so such problems are caught before users see them.

## Summary

- Android projects are Gradle builds: settings, a version catalog, module build files, manifest, sources, resources and tests.
- Build types and flavors make variants; release builds use R8 and signing; versionCode must increase.
- Keep dependencies pinned and consistent, and use the emulator, Logcat, debugger and inspectors daily.

## Key terms

- **Gradle:** The build system used by Android.
- **Version catalog:** A TOML file listing dependency versions and aliases.
- **Build variant:** A combination of build type and product flavor.
- **R8:** Android's code shrinker and optimiser.
- **Logcat:** Android's system and app log viewer.
