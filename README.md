# Gevurah Boxing: Amazon Appstore build

This repo builds the **Amazon Appstore** version of Gevurah Boxing (`com.zdmgold.gevurah`). The game itself lives in
[holydunamis1/Gevurah](https://github.com/holydunamis1/Gevurah); nothing is edited here by hand. `app/` is a copy of the
game's `app/` folder with a few Amazon changes applied by `tools/sync_from_gevurah.py`.

## What differs from the Google Play version
- `in_app_purchase` and `in_app_review` are removed: no purchases, so the Remove Ads and Restore rows are hidden in Settings.
- The Rate row opens the Amazon listing; the in-game share link points at the Amazon listing.
- Everything else is the same game, with 3D on and an automatic fall back to the 2D fight where the 3D scene cannot load.

## Workflow
1. **Actions > sync > Run workflow**: copies the latest game from Gevurah `main` and commits it here. If the main game changed
   somewhere a patch depends on, the run fails and names the patch; nothing is committed.
2. **Actions > build_amazon > Run workflow**: builds the signed APK (`gevurah-amazon` artifact) for upload to the Amazon Developer Console.

Signing secrets (same keystore as the Gevurah repo): `ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, `ANDROID_KEY_PASSWORD`.
Optional AdMob repository variables (all four or none; none means Google's test ads): `ADMOB_ANDROID_APP_ID`, `ADMOB_ANDROID_BANNER`, `ADMOB_ANDROID_INTERSTITIAL`, `ADMOB_ANDROID_REWARDED`.

## Store assets
`store/icon_114.png` and `store/icon_512.png`, made from the game's app icon. Screenshots and keyword text are supplied at submission.
