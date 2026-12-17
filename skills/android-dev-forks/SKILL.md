---
name: android-dev-forks
metadata:
  emoji: "🤖"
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
can update in place. An app already installed under another key keeps that
key until the owner agrees to a reinstall, which loses its data.

The dev APK the owner gets is a **profile build**: optimised and minified
like release (R8 on, `profileable`, not debuggable), but with the dev ID,
label, icon and the debug signing config (owner, 2026-11-28). Flutter apps
use `--profile`. Native apps get a `profile` build type made with
`initWith(release)`. Keep the plain `debug` build for local work. Project rules add their own build flags and checks.

## Configure the fork

Replace any upstream debug suffix and label, such as `.debug` and `Example
Debug`, with `.dev` and `:Example`. Keep the changes in one fork-only commit off upstream PR branches.
Check provider authorities and other places that embed the application ID.
Use `${applicationId}` in manifest authorities where possible. Update any
generated resource such as `provider_authority` that holds a hard-coded ID.

**Launcher icon.** The dev icon must be told apart from the official one
at a glance, including under a circular mask and as a themed (monochrome)
icon. If upstream ships a debug icon (AntennaPod does, under `src/debug/res`)
that passes both, use it. Otherwise make one the first time, in the debug
and profile source sets and the fork-only commit. Replace one element of
the official glyph with a bold terminal prompt (`>_`) in both the foreground
and monochrome layers, inside the adaptive icon's safe zone. Use an outline
or simplified glyph if no element can be swapped cleanly. Skip tints, corner
badges and edge stripes.
Show the 48 px icon, the circular and squircle masks, and the themed
monochrome icon together in the first icon review. After approval,
reuse the icon unchanged in every build; never redraw it.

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

Unless the owner says otherwise, treat the latest APK successfully delivered
to them at least 30 minutes ago as installed. Record delivery time, source
branch and commit, version code, and signing certificate in the project
ledger. Build from that source or a descendant and increment its version code.

Before any build, write down the issue or request it serves, the source
branch, the upstream base, and the exact commit to build. Fetch current
upstream main and confirm it is an ancestor of that commit with
`git merge-base --is-ancestor`. If several branches fit, list them for the
owner and wait for their choice. When the owner asks for a rebase, deliver
only the APK built from the rebased commit.

Build on Boat with the [boat skill](../boat/SKILL.md). **The expected key**
is the one the installed app was signed with; read it from the newest
delivered APK or the project's build ledger before signing anything, and
sign with it. Only an app that has never been installed, or one the owner
has agreed to reinstall, gets the owner's debug key at
`~/.android/debug.keystore` on `nixed`. Its
certificate SHA-256 starts with `F1:5F:E9:49`. The owner has approved copying
that keystore into an owned Boat sandbox. Set its mode to `600` and point the
variant's debug signing config at that file. If the expected key is missing
or the sandbox has a different key, provision the expected key before
building; if it cannot be found, stop and ask the owner.

Run the Android SDK build tools against the finished APK. Run `keytool`
against the trusted keystore on `nixed` or its verified copy.

```sh
aapt2 dump badging "$apk"
apksigner verify --print-certs "$apk"
keytool -list -v -keystore "$HOME/.android/debug.keystore" -alias androiddebugkey
```

Check that badging reports the exact expected application ID, version name,
and launcher label. Require successful signature verification and
compare the full signer certificate SHA-256 to the expected key's certificate,
ignoring case and colon separators. If either check fails, fix the build and
verify the new APK before sending it.

Build scripts derive the next version code themselves, one above the highest
in the project's build ledger (overridable), and use that one value
everywhere: build-number flag, asserts, ledger fields, file names. Never
hand-edit the number per build; a missed `--build-number` in a copied script
shipped a B108 labelled 107 (owner, 2026-12-17). When the version metadata is the APK's only defect,
fix the APK in place rather than rebuilding: rewrite the manifest's
`versionCode`/`versionName`, zipalign, and re-sign with the same key. Test: the
fixed APK differs from the built one only in `AndroidManifest.xml` version
fields and the signature files, and its signer SHA-256 matches the original.

## Deliver

The owner installs the APK. Never install it anywhere, including with `adb`.
Keep a copy of the verified APK and its `.sha256` file in `<repo>.research/files/`.

List the app's permissions in the first delivery message. On later deliveries,
list only permissions the build adds or changes. When applicable, call out
GrapheneOS's per-app Network and Sensors permissions. The owner can turn
Network off in the install confirmation dialog, and the app sees a loss of
connectivity when Network is off. GrapheneOS notifies the owner when the app
tries to use a sensor that the Sensors permission blocks.
[GrapheneOS permission toggles](https://grapheneos.org/features#network-permission-toggle)

Every file sent to the phone belongs to one of three folders: `fork` (a dev
build of someone else's app), `source` (an app built from the owner's own
source) and `other` (anything else). The owner keeps these folders on the
phone and files each delivery by hand, so name the file plainly
(`example-dev-1a2b3c4d.apk`) and give its folder in the delivery message.

**Label or icon change only.** When a profile APK of the current code is on
disk, patch the label and icon into it (apktool decode, edit, build, zipalign,
re-sign with the same key) instead of rebuilding, and commit the same change
to the source. Rebuild when no such APK exists.
Run these commands from that directory with `apk_name` set to the APK's file name.

```sh
sha256sum -- "$apk_name" > "$apk_name.sha256"
tailscale file cp "$apk_name" pixel-9a:
```

Use the owner's personal profile `pixel-9a` only. The work profile
`google-pixel-9a-work` has no Taildrop. After the transfer succeeds, report
the file name, its folder and the APK SHA-256 in chat.
