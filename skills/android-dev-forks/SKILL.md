---
name: android-dev-forks
description: >-
  Use when forking or building an Android app for the owner, setting up a new
  Android fork's build, or preparing any APK for the owner's phone.
---

# Android dev builds for forks

Give the fork's dev build the official application ID plus `.dev`, the
version name plus `-dev`, the launcher label `:<App>`, and its own launcher
icon. For example, `com.example.app.dev` labelled `:Example` gets its own app
data and launcher entry beside the official app (owner, 2026-11-28). Keep the dev application ID and signing key
stable across builds, and keep `versionCode` from going backward so builds
can update in place. Project rules add their own build flags and checks.

## Configure the fork

Replace any upstream debug suffix and label, such as `.debug` and `Example
Debug`, with `.dev` and `:Example`. Keep the changes in one fork-only commit off upstream PR branches.
Check provider authorities and other places that embed the application ID.
Use `${applicationId}` in manifest authorities where possible. Update any
generated resource such as `provider_authority` that holds a hard-coded ID.

**Launcher icon.** The dev icon must be told apart from the official one
at a glance. If upstream ships a debug icon (AntennaPod does, under
`src/debug/res`), use it. Otherwise make one the first time: adjust the
official icon (for example a tint shift, a corner badge or a stripe across
the foreground layer) in the debug source set, for every density and the
adaptive layers, in the fork-only commit. After that, reuse it unchanged in
every build; never redraw it.

Merge the relevant example into the app module. It assumes the manifest
uses `android:label="${appLabel}"` and `@string/app_name` is the existing
official label. Apply the placeholder to any launcher activity or alias
whose label overrides the application label.

Kotlin DSL (`build.gradle.kts`)

```kotlin
android {
    defaultConfig {
        manifestPlaceholders["appLabel"] = "@string/app_name"
    }
    buildTypes {
        getByName("debug") {
            applicationIdSuffix = ".dev"
            versionNameSuffix = "-dev"
            manifestPlaceholders["appLabel"] = ":Example"
            signingConfig = signingConfigs.getByName("debug")
        }
    }
}
```

Groovy DSL (`build.gradle`)

```groovy
android {
    defaultConfig {
        manifestPlaceholders["appLabel"] = "@string/app_name"
    }
    buildTypes {
        debug {
            applicationIdSuffix ".dev"
            versionNameSuffix "-dev"
            manifestPlaceholders["appLabel"] = ":Example"
            signingConfig signingConfigs.debug
        }
    }
}
```

Flutter's `profile` build type is copied from `debug` before these settings
apply. Set the suffixes, label, and signing config on `profile` explicitly.
If the fork ships a release-mode dev APK, set the same values and debug
signing explicitly on its fork-only release variant.

## Build and verify

Build on Boat with the [boat skill](../boat/SKILL.md). Sign every dev APK
with the owner's debug key at `~/.android/debug.keystore` on `nixed`. Its
certificate SHA-256 starts with `F1:5F:E9:49`. The owner has approved copying
that keystore into an owned Boat sandbox. Set its mode to `600` and point the
variant's debug signing config at that file. If the owner's key is missing or
the sandbox has a different key, provision the owner's key before building.

Run the Android SDK build tools against the finished APK. Run `keytool`
against the trusted keystore on `nixed` or its verified copy.

```sh
aapt2 dump badging "$apk"
apksigner verify --print-certs "$apk"
keytool -list -v -keystore "$HOME/.android/debug.keystore" -alias androiddebugkey
```

Check that badging reports the exact expected application ID, version name,
and launcher label. Require successful signature verification and
compare the full signer certificate SHA-256 to the owner's certificate,
ignoring case and colon separators. If either check fails, fix the build and
verify the new APK before sending it.

## Deliver

The owner installs the APK. Never install it anywhere, including with `adb`.
Keep a copy of the verified APK and its `.sha256` file in `<repo>.research/files/`.
Run these commands from that directory with `apk_name` set to the APK's file name.

```sh
sha256sum -- "$apk_name" > "$apk_name.sha256"
tailscale file cp "$apk_name" pixel-9a:
```

Use the owner's personal profile `pixel-9a` only. The work profile
`google-pixel-9a-work` has no Taildrop. After the transfer succeeds, report
the file name and APK SHA-256 in chat.
