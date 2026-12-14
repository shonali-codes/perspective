# Kavasha — Android app

Capacitor 9 app (`com.perspective.kavasha`, "Kavasha") that ships the Reborn game fully offline:
story, 24 paintings, narration, music and fonts are inside the app. Links back to PERSPECTIVE, the
order/payment pages and the privacy policy open the live website. Progress is the app's own.

## Build (Linux / Mac)

Needs: Node 24+, JDK 21, Android SDK (platform `android-37.0`, build-tools `37.0.0`), Python 3.

```
cd reborn/build && python3 build.py          # the website build (source of the game page)
cd ../../app
npm install
python3 build_www.py                          # -> www/  (offline copy: media, local fonts, app links)
npx cap sync android
cd android
KAVASHA_KEYSTORE_PROPS=/path/to/keystore.properties ./gradlew bundleRelease assembleRelease
```
Outputs: `android/app/build/outputs/bundle/release/app-release.aab` (upload to Play) and
`android/app/build/outputs/apk/release/app-release.apk` (install directly on a phone to test).

## Signing — keep the upload key safe

Release builds are signed with the **upload key** `kavasha-upload.jks`. It is NOT in git. Point
`KAVASHA_KEYSTORE_PROPS` at a `keystore.properties` with `storeFile`, `storePassword`, `keyAlias`,
`keyPassword` (or put that file at `app/android/keystore.properties`, which is git-ignored).
With Play App Signing, Google holds the real app-signing key; if the upload key is ever lost, the
Play Console lets you request an upload-key reset. Keep a backup (password manager / private drive).

## Every update
1. Change the game as usual (`reborn/build/*`), rebuild.
2. Raise `versionCode` (+1) and `versionName` in `android/app/build.gradle`.
3. `python3 build_www.py && npx cap sync android && ./gradlew bundleRelease`, upload the new AAB.

Store listing, data-safety and content-rating answers: `store/STORE_LISTING.md`.
