#!/usr/bin/env python3
"""Copy the game from the main Gevurah repo into this repo and apply the Amazon changes.

    python3 tools/sync_from_gevurah.py /path/to/Gevurah-checkout

What it does, in order:
  1. replaces ./app with a copy of Gevurah/app (no tests, no lockfile, no build output);
  2. drops the Google-only packages in_app_purchase and in_app_review;
  3. swaps the Google store driver for an inert one and the review service for one that
     opens the Amazon listing;
  4. hides the Remove Ads and Restore rows in Settings;
  5. points the share link at the Amazon listing.

Every patch must match exactly once. If Gevurah changed the text a patch looks for, the script
stops with a message naming the patch: nothing is ever silently skipped, so the Amazon app can
never quietly drift from the main game.
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

AMAZON_URL = 'https://www.amazon.com/gp/mas/dl/android?p=com.zdmgold.gevurah'


def fail(msg):
    sys.exit(f'SYNC FAILED: {msg}')


def patch(path, old, new, name):
    text = path.read_text()
    if text.count(old) != 1:
        fail(f'patch "{name}" found {text.count(old)} matches in {path} (expected 1); the main game changed there')
    path.write_text(text.replace(old, new))
    print(f'  ok  {name}')


def main():
    if len(sys.argv) != 2:
        fail('usage: sync_from_gevurah.py <path to Gevurah checkout>')
    src = Path(sys.argv[1]).resolve() / 'app'
    if not (src / 'pubspec.yaml').exists():
        fail(f'{src}/pubspec.yaml not found')
    dst = Path(__file__).resolve().parent.parent / 'app'

    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns('build', '.dart_tool', 'test', 'integration_test', 'pubspec.lock', '.gradle', 'local.properties', '*.jks', 'key.properties'))
    print('copied app/')

    # 2. Google-only packages
    pub = dst / 'pubspec.yaml'
    text = pub.read_text()
    text, n = re.subn(r'^[ \t]+in_app_(?:purchase|review):.*\n', '', text, flags=re.M)
    if n != 2:
        fail(f'expected to remove 2 packages from pubspec.yaml, removed {n}')
    pub.write_text(text)
    print('  ok  removed in_app_purchase and in_app_review from pubspec.yaml')

    # 3a. billing: an inert store driver
    billing = dst / 'lib/platform/billing_service.dart'
    text = billing.read_text()
    imp = "import 'package:in_app_purchase/in_app_purchase.dart';\n\n"
    start = text.find('class GoogleStoreDriver implements StoreDriver {')
    end = text.find('/// Remove Ads. With no backend')
    if imp not in text or start < 0 or end < 0 or end < start:
        fail('billing_service.dart no longer has the shape the sync expects')
    stub = '''/// Amazon build: there is no in-app purchase, so the store never answers. The class keeps
/// its name so the rest of the app is unchanged.
class GoogleStoreDriver implements StoreDriver {
  GoogleStoreDriver();

  @override
  Future<bool> isAvailable() async => false;

  @override
  Future<String?> priceText(String productId) async => null;

  @override
  Future<bool> buy(String productId) async => false;

  @override
  Future<void> restore() async {}

  @override
  Stream<StoreEvent> get events => const Stream<StoreEvent>.empty();
}

'''
    billing.write_text(text.replace(imp, '', 1)[:start - len(imp)] + stub + text.replace(imp, '', 1)[end - len(imp):])
    print('  ok  billing_service.dart uses an inert store driver')

    # 3b. review: open the Amazon listing
    (dst / 'lib/platform/review_service.dart').write_text(f"""import 'package:url_launcher/url_launcher.dart';

import '../core/ports/review_port.dart';

/// Amazon build: no in-app rating prompt; the Rate row opens the Amazon Appstore listing.
class ReviewService implements ReviewPort {{
  ReviewService();

  static final Uri _listing = Uri.parse('{AMAZON_URL}');

  @override
  Future<bool> isAvailable() async => false;

  @override
  Future<void> requestReview() async {{}}

  @override
  Future<void> openStoreListing() async {{
    await launchUrl(_listing, mode: LaunchMode.externalApplication);
  }}
}}
""")
    print('  ok  review_service.dart opens the Amazon listing')

    # 4. Settings: no Remove Ads, no Restore
    settings = dst / 'lib/screens/settings_screen.dart'
    block = """              SectionHeader(l.settingsStore),
              const PurchaseFeedback(),
              if (removed)
                EntitlementBadge(adsRemoved: true, label: l.settingsAdsRemoved)
              else
                AppRow(label: l.settingsRemoveAds, leadingIcon: AppIcons.removeAds, onPressed: onUpgrade),
              AppRow(
                label: l.settingsRestore,
                leadingIcon: AppIcons.retry,
                showChevron: false,
                onPressed: busy ? null : () => unawaited(app.entitlement.restore()),
              ),
"""
    patch(settings, block, '', 'Settings hides Remove Ads and Restore')
    patch(settings, "import '../widgets/entitlement_badge.dart';\n", '', 'Settings drops the unused badge import')
    patch(settings, "import '../providers/entitlement_provider.dart';\n", '', 'Settings drops the unused provider import')
    patch(settings, "import 'parts/purchase_feedback.dart';\n", '', 'Settings drops the unused feedback import')
    patch(settings, "          final bool removed = app.entitlement.value.adsRemoved;\n          final bool busy = app.entitlement.value.activity != EntitlementActivity.idle;\n", '', 'Settings drops the unused locals')

    # 5. share link
    patch(dst / 'lib/core/config/app_config.dart', "'https://play.google.com/store/apps/details?id=com.zdmgold.gevurah'", f"'{AMAZON_URL}'", 'share link points at Amazon')

    sha = subprocess.run(['git', '-C', str(src.parent), 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip() or 'unknown'
    (dst.parent / 'SYNCED_FROM.txt').write_text(f'holydunamis1/Gevurah {sha}\n')
    print(f'done: synced from Gevurah {sha[:7]}')


if __name__ == '__main__':
    main()
