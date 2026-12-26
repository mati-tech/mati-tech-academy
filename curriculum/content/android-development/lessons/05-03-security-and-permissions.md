---
title: Security and permissions
module: 5
position: 3
minutes: 45
objectives:
  - Request runtime permissions well
  - Protect data and network traffic
  - Avoid common vulnerabilities
skills: [android-data-quality-release]
sources:
  - title: "Android Developers: Request runtime permissions"
    url: https://developer.android.com/training/permissions/requesting
  - title: "Android Developers: Security checklist and best practices"
    url: https://developer.android.com/privacy-and-security/security-tips
  - title: "OWASP Mobile Application Security (MASVS and MASTG)"
    url: https://mas.owasp.org/
---

## Why this matters

Phones hold people's messages, photos, locations, health data and bank access. Android's sandbox and permission system protect users, but apps can still leak data through exported components, unencrypted storage, insecure network settings, overly broad permissions or secrets embedded in the APK. Google Play reviews permissions and data-safety declarations, and a single vulnerability can expose every user. Security has to be built in from the start.

## Permissions

- **Install-time** permissions (internet, vibration) are granted automatically; **runtime** (dangerous) permissions (camera, location, contacts, notifications on Android 13+) need user approval.
- Ask **in context**, when the user starts the feature, explain why if the system says a rationale is appropriate, and handle denial gracefully (the feature degrades, the app keeps working). After two denials, Android stops showing the dialog; offer a link to settings.
- Prefer **permission-free alternatives**: the photo picker instead of storage permissions, approximate instead of precise location, the system camera intent instead of the camera permission, Credential Manager for sign-in.

```kotlin
val launcher = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
    if (granted) startScanning() else showMessage("Scanning needs the camera. You can still enter the code by hand.")
}
Button(onClick = { launcher.launch(Manifest.permission.CAMERA) }) { Text("Scan code") }
```

## Auditing the manifest

Many vulnerabilities are visible in the manifest. The example parses a manifest (as found in a merged APK) and flags common problems:

```python
import xml.etree.ElementTree as ET
manifest = '''<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="com.example.shop">
  <uses-permission android:name="android.permission.INTERNET"/>
  <uses-permission android:name="android.permission.READ_CONTACTS"/>
  <uses-permission android:name="android.permission.ACCESS_FINE_LOCATION"/>
  <application android:allowBackup="true" android:usesCleartextTraffic="true" android:debuggable="true">
    <activity android:name=".MainActivity" android:exported="true">
      <intent-filter><action android:name="android.intent.action.MAIN"/><category android:name="android.intent.category.LAUNCHER"/></intent-filter>
    </activity>
    <activity android:name=".admin.RefundActivity" android:exported="true"/>
    <provider android:name=".data.OrdersProvider" android:authorities="com.example.shop.orders" android:exported="true"/>
    <receiver android:name=".PushReceiver" android:exported="true" android:permission="com.google.android.c2dm.permission.SEND"/>
  </application>
</manifest>'''
A = "{http://schemas.android.com/apk/res/android}"
root = ET.fromstring(manifest); app = root.find("application")
findings = []
for attr, msg in [("debuggable", "debuggable build: anyone can attach a debugger"), ("usesCleartextTraffic", "cleartext HTTP allowed"),
                  ("allowBackup", "backups enabled: review which data is backed up (dataExtractionRules)")]:
    if app.get(A + attr) == "true": findings.append(msg)
for comp in app:
    name, exported = comp.get(A + "name"), comp.get(A + "exported") == "true"
    launcher = comp.find("intent-filter/category[@" + A + "name='android.intent.category.LAUNCHER']") is not None
    if exported and not launcher and comp.get(A + "permission") is None:
        findings.append(f"{comp.tag} {name} is exported without a permission: other apps can start or query it")
for p in root.findall("uses-permission"):
    n = p.get(A + "name").split(".")[-1]
    if n in ("READ_CONTACTS", "ACCESS_FINE_LOCATION"): findings.append(f"dangerous permission {n}: is it needed? is there a permission-free alternative?")
for f in findings: print("-", f)
```

```text
- debuggable build: anyone can attach a debugger
- cleartext HTTP allowed
- backups enabled: review which data is backed up (dataExtractionRules)
- activity .admin.RefundActivity is exported without a permission: other apps can start or query it
- provider .data.OrdersProvider is exported without a permission: other apps can start or query it
- dangerous permission READ_CONTACTS: is it needed? is there a permission-free alternative?
- dangerous permission ACCESS_FINE_LOCATION: is it needed? is there a permission-free alternative?
```

The audit flags a debuggable build, cleartext traffic, backups to review, a refund screen and a content provider that any app could open (an exported provider without permissions can leak every order), and two sensitive permissions to justify. The launcher activity and the push receiver protected by a permission are fine. Android Studio's lint and tools such as MobSF run checks like these automatically.

## Protecting data

- Keep sensitive data in **app-specific storage** (private to your app), not shared storage.
- Encrypt highly sensitive data with keys held in the **Android Keystore** (hardware-backed on most devices); never hard-code keys.
- Use authenticated encryption (AES-GCM) so tampering is detected, as the example shows with the JDK's crypto (on Android, the key would come from the Keystore):

```kotlin
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.spec.GCMParameterSpec

fun main() {
    val key = KeyGenerator.getInstance("AES").apply { init(256) }.generateKey()   // Android: KeyGenParameterSpec in AndroidKeyStore
    val cipher = Cipher.getInstance("AES/GCM/NoPadding").apply { init(Cipher.ENCRYPT_MODE, key) }
    val iv = cipher.iv
    val sealed = cipher.doFinal("""{"token":"refresh-abc123","user":42}""".toByteArray())
    println("stored: ${sealed.size} bytes, iv ${iv.size} bytes, readable text visible? ${String(sealed, Charsets.ISO_8859_1).contains("refresh")}")
    fun open(data: ByteArray) = Cipher.getInstance("AES/GCM/NoPadding").apply { init(Cipher.DECRYPT_MODE, key, GCMParameterSpec(128, iv)) }.doFinal(data)
    println("decrypted: ${String(open(sealed))}")
    val tampered = sealed.copyOf().also { it[5] = (it[5].toInt() xor 1).toByte() }
    try { open(tampered); println("tampering not detected!") } catch (e: Exception) { println("tampered data rejected: ${e.javaClass.simpleName}") }
}
```

```text
stored: 52 bytes, iv 12 bytes, readable text visible? false
decrypted: {"token":"refresh-abc123","user":42}
tampered data rejected: AEADBadTagException
```

## Network and code

- HTTPS everywhere (cleartext is blocked by default since API 28); use a **network security config** for exceptions in debug only; consider certificate pinning carefully (it can break apps when certificates rotate).
- **No secrets in the APK**: anything in the app can be extracted. Keep API secrets on your server; use short-lived tokens; Play Integrity API to check the app and device.
- Validate data from intents, deep links and other apps; use `PendingIntent.FLAG_IMMUTABLE`; avoid `WebView` JavaScript bridges to untrusted content.
- Keep dependencies updated; enable R8; follow **OWASP MASVS** for a full checklist.

## Common mistakes

- **Asking for every permission at first launch.**
- **Exported components without protection.**
- **API keys and secrets in code** or `BuildConfig`.
- **Logging tokens and personal data** to Logcat.
- **Shipping debuggable builds** or cleartext traffic.

## Try it

A delivery app asks for precise background location at first launch "to show nearby restaurants". What would you change?

Possible answer: ask for location only when the user opens the "nearby" feature, request approximate foreground location (enough for nearby restaurants), offer manual address entry if denied, explain the benefit in the UI before the system dialog; request precise or background location only for features that truly need them (live courier tracking for couriers, not customers), justify them in the Play Console data-safety and permission declarations, and stop location updates when not needed.

## Summary

- Request runtime permissions in context with graceful fallbacks; prefer permission-free alternatives.
- Audit manifests for exported components, debuggable builds, cleartext traffic and backups; protect data with app storage and Keystore-backed authenticated encryption.
- Use HTTPS, keep secrets off the device, validate inputs and follow OWASP MASVS.

## Key terms

- **Runtime permission:** A permission the user grants while the app is running.
- **Exported component:** An activity, service, receiver or provider other apps can access.
- **Android Keystore:** A system store for cryptographic keys, often hardware-backed.
- **AES-GCM:** Authenticated encryption that detects tampering.
- **OWASP MASVS:** The Mobile Application Security Verification Standard.
