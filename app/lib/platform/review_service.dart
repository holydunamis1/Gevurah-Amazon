import 'package:url_launcher/url_launcher.dart';

import '../core/ports/review_port.dart';

/// Amazon build: no in-app rating prompt; the Rate row opens the Amazon Appstore listing.
class ReviewService implements ReviewPort {
  ReviewService();

  static final Uri _listing = Uri.parse('https://www.amazon.com/gp/mas/dl/android?p=com.zdmgold.gevurah');

  @override
  Future<bool> isAvailable() async => false;

  @override
  Future<void> requestReview() async {}

  @override
  Future<void> openStoreListing() async {
    await launchUrl(_listing, mode: LaunchMode.externalApplication);
  }
}
