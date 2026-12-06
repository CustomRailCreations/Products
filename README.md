# Custom Rail Creations Products

**Pixel Xpress help:** https://customrailcreations.com/pages/pixel-xpress-help

The help pages are shown on our website, customrailcreations.com. Their text is kept and reviewed here:

- `shopify/help/`: the Pixel Xpress help center and guides

Change a page by pull request. After it is merged, `python3 tools/publish_shopify.py` shows what would change
(dry run) and `python3 tools/publish_shopify.py --apply` publishes it to Shopify. The script reads the store
credentials from the macOS Keychain at run time; none are kept in this repository.

| Source | Page |
|---|---|
| `shopify/help/pixel-xpress-help.md` | https://customrailcreations.com/pages/pixel-xpress-help |
| `shopify/help/getting-started.md` | https://customrailcreations.com/pages/pixel-xpress-help-getting-started |
| `shopify/help/mobile-app.md` | https://customrailcreations.com/pages/pixel-xpress-help-mobile-app |
| `shopify/help/display-buttons.md` | https://customrailcreations.com/pages/pixel-xpress-help-display-buttons |
| `shopify/help/power.md` | https://customrailcreations.com/pages/pixel-xpress-help-power |
| `shopify/help/update-over-wifi.md` | https://customrailcreations.com/pages/pixel-xpress-help-update-over-wifi |
| `shopify/help/troubleshooting.md` | https://customrailcreations.com/pages/pixel-xpress-help-troubleshooting |
| `shopify/help/repair-with-flasher.md` | https://customrailcreations.com/pages/pixel-xpress-help-repair-with-flasher |

The old GitHub Pages site (https://customrailcreations.github.io/Products/) is retired (D235, 2026-12-06): every
page there is a short "This page moved" note that forwards to customrailcreations.com (the home page and the
support page go to the help center, the privacy page to the app privacy policy, the old help and product pages
to their new pages). Keep these forwarding pages: older iPhone, Mac and Windows app versions still open the old
help address. The ICBM Launch Animation page is retired too (D233): animations are bought only in the app's
Animation shop, and the old address forwards to the help center.
App releases and the Pixel Xpress Flasher are on the [Releases page](https://github.com/CustomRailCreations/Products/releases).

Support: [support@customrailcreations.com](mailto:support@customrailcreations.com) ·
[Privacy policy](https://customrailcreations.com/pages/pixel-xpress-app-privacy) · [Shop](https://customrailcreations.com)
