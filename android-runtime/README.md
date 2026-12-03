# Gret Native Android Runtime

This companion APK renders Gret UI instructions as real Android widgets. It is independent of a browser and does not use JavaScript or HTML.

## Build

From the repository root, with Android SDK and Gradle 8.9 installed:

```sh
cd android-runtime
gradle assembleDebug
```

APK: `app/build/outputs/apk/debug/app-debug.apk`

Install it on the Android device:

```sh
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

On-device Termux can also install the APK with `termux-open` or Android's package installer.

The Gret compiler starts `com.gret.runtime/.MainActivity` through Android Activity Manager (`am`) when a source program contains the creator-defined `button(input(click))` instruction.
